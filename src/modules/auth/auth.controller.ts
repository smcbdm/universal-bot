import { Body, Controller, Get, Post, Req, UseGuards } from '@nestjs/common';
import { Request } from 'express';
import { AuthService } from './auth.service';
import { LoginDto } from './dto/login.dto';
import { AuthenticatedAdmin, JwtAuthGuard } from './jwt-auth.guard';

@Controller('auth')
export class AuthController {
  constructor(private readonly auth: AuthService) {}

  @Post('login')
  login(@Body() body: LoginDto, @Req() request: Request) {
    return this.auth.login(body.email, body.password, request.ip ?? 'unknown');
  }

  @Get('me')
  @UseGuards(JwtAuthGuard)
  getCurrentAdmin(@Req() request: Request) {
    return (request as Request & { admin: AuthenticatedAdmin }).admin;
  }
}
