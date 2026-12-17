import { Module } from '@nestjs/common';
import { ConfigModule } from '@nestjs/config';
import * as Joi from 'joi';
import { HealthModule } from './modules/health/health.module';

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      validationSchema: Joi.object({
        NODE_ENV: Joi.string()
          .valid('development', 'test', 'production')
          .default('development'),
        PORT: Joi.number().port().default(3000),
        APP_NAME: Joi.string().default('universal-bot'),
        DATABASE_URL: Joi.string().uri({ scheme: ['postgres', 'postgresql'] }).optional(),
        REDIS_URL: Joi.string().uri({ scheme: ['redis', 'rediss'] }).optional(),
      }),
    }),
    HealthModule,
  ],
})
export class AppModule {}
