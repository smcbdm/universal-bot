import { Controller, Get, ServiceUnavailableException } from '@nestjs/common';
import { DatabaseService } from '../database/database.service';
import { RedisHealthService } from './redis-health.service';

@Controller('health')
export class HealthController {
  constructor(
    private readonly database: DatabaseService,
    private readonly redis: RedisHealthService,
  ) {}

  @Get()
  getLiveness(): { status: string; service: string; timestamp: string } {
    return {
      status: 'ok',
      service: 'universal-bot-api',
      timestamp: new Date().toISOString(),
    };
  }

  @Get('ready')
  async getReadiness() {
    const [postgres, redis] = await Promise.all([
      this.database.checkConnection(),
      this.redis.checkConnection(),
    ]);
    const ready = postgres && redis;
    const result = {
      status: ready ? 'ok' : 'unavailable',
      dependencies: {
        postgres: postgres ? 'ok' : 'unavailable',
        redis: redis ? 'ok' : 'unavailable',
      },
      timestamp: new Date().toISOString(),
    };
    if (!ready) throw new ServiceUnavailableException(result);
    return result;
  }
}
