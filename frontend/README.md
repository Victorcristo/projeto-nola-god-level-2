# Nola Dashboard Frontend

Frontend React com Vite e Tailwind CSS para o sistema de analytics e dashboard builder.

## 🚀 Tecnologias

- **React 18** - Biblioteca para interfaces
- **TypeScript** - Tipagem estática
- **Vite** - Build tool rápido
- **Tailwind CSS** - Framework CSS utility-first
- **React Router Dom** - Roteamento
- **React Query** - Estado de servidor e cache
- **Recharts** - Biblioteca de gráficos
- **Lucide React** - Ícones
- **React DnD** - Drag and drop

## 📁 Estrutura do Projeto

```
frontend/
├── public/                 # Arquivos estáticos
├── src/
│   ├── components/        # Componentes reutilizáveis
│   │   ├── Sidebar.tsx    # Barra lateral com widgets
│   │   ├── DashboardCanvas.tsx # Área de drag & drop
│   │   └── Widget.tsx     # Componente de widget
│   ├── pages/            # Páginas da aplicação
│   │   ├── Login.tsx     # Página de login
│   │   └── DashboardBuilder.tsx # Dashboard principal
│   ├── hooks/            # Hooks customizados
│   ├── services/         # APIs e serviços
│   ├── types/            # Tipos TypeScript
│   ├── lib/              # Utilitários
│   └── main.tsx          # Ponto de entrada
├── Dockerfile            # Build de produção
├── Dockerfile.dev        # Build de desenvolvimento
├── package.json
└── tailwind.config.js
```

## 🎨 Funcionalidades

### ✅ Autenticação
- **Mock Login**: Sistema de login simulado
- **Credenciais**: admin@nola.com / admin123
- **Proteção de rotas**: Redirecionamento automático

### ✅ Dashboard Builder
- **Drag & Drop**: Arraste widgets da sidebar para o canvas
- **Widgets Disponíveis**:
  - 📊 Gráficos (Bar, Line, Pie)
  - 📋 Tabelas
  - 📈 KPIs e Métricas
  - 🎯 Componentes personalizados

### ✅ Widgets Integrados
- **Top Produtos** - Produtos mais vendidos
- **Tendências de Vendas** - Evolução temporal
- **Distribuição de Clientes** - Segmentação
- **Tempo de Entrega** - Análise por região
- **Clientes Inativos** - Identificação de churn
- **KPIs de Receita** - Métricas financeiras

### ✅ Funcionalidades do Canvas
- **Layout Flexível**: Posicionamento livre dos widgets
- **Grid Visual**: Grade para alinhamento
- **Redimensionamento**: Widgets responsivos
- **Salvar/Carregar**: Persistência do layout
- **Exportar**: Download da configuração

## 🛠️ Desenvolvimento

### Pré-requisitos
```bash
# Node.js 18+
node --version

# npm ou yarn
npm --version
```

### Instalação
```bash
# Entrar no diretório
cd frontend

# Instalar dependências
npm install

# Copiar arquivo de ambiente
cp .env.example .env

# Iniciar desenvolvimento
npm run dev
```

### Scripts Disponíveis
```bash
# Desenvolvimento
npm run dev

# Build de produção
npm run build

# Preview da build
npm run preview

# Linting
npm run lint
```

## 🐳 Docker

### Desenvolvimento
```bash
# Via docker-compose (recomendado)
docker-compose up frontend

# Build manual
docker build -f Dockerfile.dev -t nola-frontend-dev .
docker run -p 5173:5173 nola-frontend-dev
```

### Produção
```bash
# Build de produção
docker build -f Dockerfile -t nola-frontend .
docker run -p 80:80 nola-frontend
```

## 🎨 Design System

### Cores Primárias
```css
/* Azul principal */
primary-50: #eff6ff
primary-500: #3b82f6  
primary-600: #2563eb
primary-700: #1d4ed8

/* Cinzas */
gray-50: #f9fafb
gray-500: #6b7280
gray-900: #111827
```

### Componentes CSS
```css
/* Botões */
.btn-primary    /* Botão principal azul */
.btn-secondary  /* Botão secundário cinza */
.btn-outline    /* Botão com borda */

/* Cartões */
.card           /* Card base branco */
.widget-container /* Container de widget */

/* Inputs */
.input          /* Input base com foco */

/* Drag & Drop */
.drop-zone      /* Zona de drop */
.widget-dragging /* Widget sendo arrastado */
```

## 📊 Integração com API

### Configuração
```bash
# .env
VITE_API_URL=http://localhost:8000/api/v1
```

### Endpoints Utilizados
```typescript
// Analytics
GET /analytics/top-products
GET /analytics/delivery-time  
GET /analytics/inactive-customers
GET /analytics/sales-trends

// Health Check
GET /health
GET /health/database
```

### Hooks de API
```typescript
// Hooks customizados
useTopProducts(params)
useDeliveryTime(params)
useInactiveCustomers(params)
useSalesTrends(params)
useHealthCheck()
```

## 🎯 Componentes Principais

### Login (`pages/Login.tsx`)
- Interface de autenticação
- Validação de credenciais
- Redirecionamento automático
- Design responsivo

### Sidebar (`components/Sidebar.tsx`)
- Lista de widgets disponíveis
- Drag and drop configurado
- Categorização por tipo
- Instruções de uso

### DashboardCanvas (`components/DashboardCanvas.tsx`)
- Área de construção do dashboard
- Drop zone para widgets
- Toolbar com ações (salvar, carregar, exportar)
- Grid visual para alinhamento
- Estado vazio com instruções

### Widget (`components/Widget.tsx`)
- Componente base para todos os widgets
- Suporte a gráficos (Recharts)
- Tabelas responsivas
- KPIs com indicadores de tendência
- Modo expandido/fullscreen
- Ações (editar, remover)

## 🔧 Configurações

### Vite (`vite.config.ts`)
```typescript
// Alias para imports
'@/*': ['./src/*']

// Server config
server: {
  port: 5173,
  host: true,
  strictPort: true
}
```

### Tailwind (`tailwind.config.js`)
```javascript
// Extensões do tema
colors: {
  primary: { /* cores personalizadas */ }
}

// Animações customizadas
animation: {
  'fade-in': 'fadeIn 0.5s ease-in-out',
  'slide-in': 'slideIn 0.3s ease-out'
}
```

## 🚀 Deploy

### Produção
```bash
# Build otimizada
npm run build

# Preview local
npm run preview

# Docker production
docker build -f Dockerfile -t nola-frontend .
```

### Nginx
- Configuração incluída em `nginx.conf`
- Compressão gzip habilitada
- Cache de assets estáticos
- Fallback para SPA routing
- Headers de segurança

## 🧪 Testing

### Estrutura de Testes (Planejado)
```bash
src/
├── __tests__/          # Testes unitários
├── components/
│   └── __tests__/      # Testes de componentes
└── pages/
    └── __tests__/      # Testes de páginas
```

### Ferramentas Sugeridas
- **Vitest** - Test runner
- **React Testing Library** - Testes de componentes
- **MSW** - Mock de APIs
- **Playwright** - Testes E2E

## 📝 Melhorias Futuras

### Funcionalidades
- [ ] Editor de widgets avançado
- [ ] Templates de dashboard
- [ ] Filtros globais
- [ ] Exportação para PDF
- [ ] Compartilhamento de dashboards
- [ ] Notificações em tempo real
- [ ] Temas personalizáveis

### Performance
- [ ] Code splitting por rota
- [ ] Lazy loading de componentes
- [ ] Virtualização de listas grandes
- [ ] Cache inteligente de dados
- [ ] PWA (Progressive Web App)

### UX/UI
- [ ] Modo escuro
- [ ] Tour guiado
- [ ] Atalhos de teclado
- [ ] Responsividade mobile
- [ ] Internacionalização (i18n)

## 🐛 Troubleshooting

### Problemas Comuns

**Erro de conexão com API**
```bash
# Verificar se backend está rodando
curl http://localhost:8000/health

# Verificar variável de ambiente
echo $VITE_API_URL
```

**Problemas de build**
```bash
# Limpar cache
npm run build -- --force

# Reinstalar dependências
rm -rf node_modules package-lock.json
npm install
```

**Erro de CORS**
```bash
# Verificar configuração do backend
# Frontend deve acessar http://localhost:8000
```

## 📞 Suporte

Para dúvidas e problemas:
1. Verificar logs do console do navegador
2. Verificar logs do container Docker
3. Consultar documentação da API backend
4. Verificar configurações de ambiente

---

**Desenvolvido com ❤️ usando React + TypeScript + Tailwind CSS**