import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { Socket } from 'node:net';

@Injectable()
export class RedisHealthService {
  constructor(private readonly config: ConfigService) {}

  async checkConnection(): Promise<boolean> {
    const urlValue = this.config.get<string>('REDIS_URL');
    if (!urlValue) return false;

    let url: URL;
    try {
      url = new URL(urlValue);
    } catch {
      return false;
    }
    if (url.protocol !== 'redis:') return false;

    return new Promise<boolean>((resolve) => {
      const socket = new Socket();
      let settled = false;
      const finish = (healthy: boolean) => {
        if (settled) return;
        settled = true;
        socket.destroy();
        resolve(healthy);
      };

      socket.setTimeout(2000);
      socket.once('error', () => finish(false));
      socket.once('timeout', () => finish(false));
      socket.connect(Number(url.port || 6379), url.hostname, () => {
        const command = url.password
          ? `AUTH ${url.password}\r\nPING\r\n`
          : 'PING\r\n';
        socket.write(command);
      });
      let response = '';
      socket.on('data', (chunk: Buffer) => {
        response += chunk.toString('utf8');
        if (response.includes('+PONG')) finish(true);
        if (response.startsWith('-')) finish(false);
      });
    });
  }
}
