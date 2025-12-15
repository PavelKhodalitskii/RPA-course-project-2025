/// <reference types="vite/client" />
/// <reference types="vite/types/importMeta.d.ts" />

interface ImportMetaEnv {
    readonly VITE_API_HOST: string;
    readonly VITE_API_PORT: string;
}

interface ImportMeta {
    readonly env: ImportMetaEnv;
}