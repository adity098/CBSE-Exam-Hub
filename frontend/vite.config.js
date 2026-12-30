import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
export default defineConfig(({mode})=>({base:mode==='pages'?'/CBSE-Exam-Hub/':'/',plugins:[react(),tailwindcss()],server:{proxy:{'/api':{target:'http://127.0.0.1:8000',timeout:120000,proxyTimeout:120000}}}}));
