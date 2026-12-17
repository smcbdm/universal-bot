import {
  CanActivate,
  ExecutionContext,
  Injectable,
  UnauthorizedException,
} from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { createHmac, timingSafeEqual } from 'node:crypto';
import { Request } from 'express';

export interface AuthenticatedAdmin {
  sub: string;
  email: string;
  role: 'owner';
}

interface JwtPayload extends AuthenticatedAdmin {
  iat: number;
  exp: number;
}

@Injectable()
export class JwtAuthGuard implements CanActivate {
  constructor(private readonly config: ConfigService) {}

  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest<Request>();
    const authorization = request.headers.authorization;
    if (!authorization?.startsWith('Bearer ')) {
      throw new UnauthorizedException('Authentication required');
    }

    const token = authorization.slice(7);
    const parts = token.split('.');
    if (parts.length !== 3) {
      throw new UnauthorizedException('Invalid access token');
    }

    let header: { alg?: string; typ?: string };
    try {
      header = JSON.parse(Buffer.from(parts[0], 'base64url').toString('utf8')) as {
        alg?: string;
        typ?: string;
      };
    } catch {
      throw new UnauthorizedException('Invalid access token');
    }
    if (header.alg !== 'HS256' || header.typ !== 'JWT') {
      throw new UnauthorizedException('Invalid access token');
    }

    const secret = this.config.getOrThrow<string>('JWT_SECRET');
    const expected = createHmac('sha256', secret)
      .update(`${parts[0]}.${parts[1]}`)
      .digest();
    let supplied: Buffer;
    try {
      supplied = Buffer.from(parts[2], 'base64url');
    } catch {
      throw new UnauthorizedException('Invalid access token');
    }
    if (supplied.length !== expected.length || !timingSafeEqual(supplied, expected)) {
      throw new UnauthorizedException('Invalid access token');
    }

    let payload: JwtPayload;
    try {
      payload = JSON.parse(Buffer.from(parts[1], 'base64url').toString('utf8')) as JwtPayload;
    } catch {
      throw new UnauthorizedException('Invalid access token');
    }

    const now = Math.floor(Date.now() / 1000);
    if (
      typeof payload.sub !== 'string' ||
      typeof payload.email !== 'string' ||
      payload.role !== 'owner' ||
      typeof payload.exp !== 'number' ||
      payload.exp <= now
    ) {
      throw new UnauthorizedException('Expired or invalid access token');
    }

    (request as Request & { admin?: AuthenticatedAdmin }).admin = {
      sub: payload.sub,
      email: payload.email,
      role: payload.role,
    };
    return true;
  }
}
