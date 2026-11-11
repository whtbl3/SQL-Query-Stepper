import type { Plugin } from "vite";
export function compileContent(includeDrafts?: boolean): Promise<string>;
export function contentPlugin(): Plugin;
export function assertPublicModule(path: string): void;
export function assertPublicSource(source: string, path: string): void;
