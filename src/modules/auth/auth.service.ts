import {
  Injectable,
  Logger,
  OnModuleInit,
  HttpException,
  HttpStatus,
  UnauthorizedException,
} from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { createHmac, randomBytes, scrypt as scryptCallback, timingSafeEqual } from 'node:crypto';
import { QueryResultRow } from 'pg';
import { DatabaseService } from '../database/database.service';

const scryptAsync = (
  password: string,
  salt: Buffer,
  keyLength: number,
  options: { N: number; r: number; p: number; maxmem: number },
): Promise<Buffer> =>
  new Promise((resolve, reject) => {
    scryptCallback(password, salt, keyLength, options, (error, derivedKey) => {
      if (error) reject(error);
      else resolve(derivedKey);
    });
  });
const SCRYPT_OPTIONS = { N: 16384, r: 8, p: 1, maxmem: 64 * 1024 * 1024 };
const DUMMY_HASH =
  'scrypt$16384$8$1$Y2hhbmdlLW1lLXNhbHQ$AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';

interface AdminRow extends QueryResultRow {
  id: string;
  email: string;
  password_hash: string;
  role: 'owner';
}

@Injectable()
export class AuthService implements OnModuleInit {
  private readonly logger = new Logger(AuthService.name);
  private readonly failedLogins = new Map<string, { count: number; resetAt: number }>();

  constructor(
    private readonly database: DatabaseService,
    private readonly config: ConfigService,
  ) {}

  async onModuleInit(): Promise<void> {
    const email = this.config.getOrThrow<string>('ADMIN_EMAIL').trim().toLowerCase();
    const password = this.config.getOrThrow<string>('ADMIN_PASSWORD');
    const existing = await this.database.query<AdminRow>(
      'SELECT id, email, password_hash, role FROM admin_users WHERE role = $1 LIMIT 1',
      ['owner'],
    );

    if (existing.rows.length > 0) {
      if (existing.rows[0].email !== email) {
        throw new Error(
          'ADMIN_EMAIL does not match the existing owner account. Update the environment to the existing owner email.',
        );
      }
      this.logger.log('Owner account found; stored password was not changed.');
      return;
    }

    const passwordHash = await this.hashPassword(password);
    await this.database.query(
      `INSERT INTO admin_users (email, password_hash, role)
       VALUES ($1, $2, 'owner')
       ON CONFLICT DO NOTHING`,
      [email, passwordHash],
    );

    const created = await this.database.query(
      'SELECT id FROM admin_users WHERE email = $1 AND role = $2',
      [email, 'owner'],
    );
    if (created.rows.length !== 1) {
      throw new Error('Could not initialize the single owner account.');
    }
    this.logger.log('Initial owner account initialized.');
  }

  async login(emailInput: string, password: string, clientIp: string): Promise<{
    access_token: string;
    token_type: 'Bearer';
    expires_in: number;
  }> {
    const nowMs = Date.now();
    for (const [ip, state] of this.failedLogins) {
      if (state.resetAt <= nowMs) this.failedLogins.delete(ip);
    }
    const attempts = this.failedLogins.get(clientIp);
    if (attempts && attempts.count >= 5 && attempts.resetAt > nowMs) {
      throw new HttpException('Too many login attempts. Try again later.', HttpStatus.TOO_MANY_REQUESTS);
    }

    const email = emailInput.trim().toLowerCase();
    const result = await this.database.query<AdminRow>(
      `SELECT id, email, password_hash, role
       FROM admin_users
       WHERE email = $1 AND role = 'owner' AND is_active = TRUE
       LIMIT 1`,
      [email],
    );
    const admin = result.rows[0];
    const valid = await this.verifyPassword(password, admin?.password_hash ?? DUMMY_HASH);
    if (!admin || !valid) {
      const current = this.failedLogins.get(clientIp);
      this.failedLogins.set(clientIp, {
        count: current && current.resetAt > nowMs ? current.count + 1 : 1,
        resetAt: current && current.resetAt > nowMs ? current.resetAt : nowMs + 15 * 60 * 1000,
      });
      throw new UnauthorizedException('Email or password is incorrect');
    }
    this.failedLogins.delete(clientIp);

    await this.database.query(
      'UPDATE admin_users SET last_login_at = NOW(), updated_at = NOW() WHERE id = $1',
      [admin.id],
    );

    const now = Math.floor(Date.now() / 1000);
    const expiresIn = 3600;
    const header = this.base64url(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
    const payload = this.base64url(
      JSON.stringify({
        sub: admin.id,
        email: admin.email,
        role: admin.role,
        iat: now,
        exp: now + expiresIn,
      }),
    );
    const unsigned = `${header}.${payload}`;
    const signature = createHmac('sha256', this.config.getOrThrow<string>('JWT_SECRET'))
      .update(unsigned)
      .digest('base64url');

    return {
      access_token: `${unsigned}.${signature}`,
      token_type: 'Bearer',
      expires_in: expiresIn,
    };
  }

  private async hashPassword(password: string): Promise<string> {
    const salt = randomBytes(16);
    const derived = (await scryptAsync(password, salt, 64, SCRYPT_OPTIONS)) as Buffer;
    return `scrypt$16384$8$1$${salt.toString('base64url')}$${derived.toString('base64url')}`;
  }

  private async verifyPassword(password: string, encoded: string): Promise<boolean> {
    const [algorithm, n, r, p, saltText, hashText] = encoded.split('$');
    if (algorithm !== 'scrypt' || n !== '16384' || r !== '8' || p !== '1') {
      return false;
    }
    try {
      const salt = Buffer.from(saltText, 'base64url');
      const expected = Buffer.from(hashText, 'base64url');
      const actual = (await scryptAsync(password, salt, expected.length, SCRYPT_OPTIONS)) as Buffer;
      return expected.length === actual.length && timingSafeEqual(expected, actual);
    } catch {
      return false;
    }
  }

  private base64url(value: string): string {
    return Buffer.from(value, 'utf8').toString('base64url');
  }
}
