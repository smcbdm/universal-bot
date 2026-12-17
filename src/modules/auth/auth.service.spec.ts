import { beforeEach, describe, expect, it, jest } from '@jest/globals';
import { UnauthorizedException } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { DatabaseService } from '../database/database.service';
import { AuthService } from './auth.service';

describe('AuthService', () => {
  const email = 'owner@example.com';
  const password = 'a-long-test-password';
  const secret = 'test-jwt-secret-that-is-at-least-32-characters';
  let storedHash = '';

  const database = {
    query: jest.fn(async (sql: string, values: unknown[] = []) => {
      if (sql.includes('SELECT id, email, password_hash, role FROM admin_users')) {
        return { rows: storedHash ? [{ id: 'owner-id', email, password_hash: storedHash, role: 'owner' }] : [] };
      }
      if (sql.includes('INSERT INTO admin_users')) {
        storedHash = String(values[1]);
        return { rows: [] };
      }
      if (sql.includes('SELECT id FROM admin_users')) {
        return { rows: [{ id: 'owner-id' }] };
      }
      if (sql.includes('WHERE email = $1 AND role')) {
        return {
          rows: [{ id: 'owner-id', email, password_hash: storedHash, role: 'owner' }],
        };
      }
      return { rows: [] };
    }),
  };

  const configValues: Record<string, string> = {
    ADMIN_EMAIL: email,
    ADMIN_PASSWORD: password,
    JWT_SECRET: secret,
  };
  const config = {
    getOrThrow: (key: string) => configValues[key],
  };

  let service: AuthService;

  beforeEach(() => {
    storedHash = '';
    database.query.mockClear();
    service = new AuthService(
      database as unknown as DatabaseService,
      config as unknown as ConfigService,
    );
  });

  it('creates one owner account with a password hash, not plaintext', async () => {
    await service.onModuleInit();

    expect(storedHash).toMatch(/^scrypt\$16384\$8\$1\$/);
    expect(storedHash).not.toBe(password);
    expect(database.query).toHaveBeenCalledTimes(3);
  });

  it('issues a signed bearer token for the configured owner', async () => {
    await service.onModuleInit();

    const result = await service.login(email, password, '127.0.0.1');

    expect(result.token_type).toBe('Bearer');
    expect(result.expires_in).toBe(3600);
    expect(result.access_token.split('.')).toHaveLength(3);
  });

  it('rejects an incorrect password', async () => {
    await service.onModuleInit();

    await expect(service.login(email, 'incorrect-password', '127.0.0.1'))
      .rejects.toBeInstanceOf(UnauthorizedException);
  });
});
