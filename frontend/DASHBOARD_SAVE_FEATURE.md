# 💾 Funcionalidade de Salvar Dashboards

Implementação completa para salvar, compartilhar e gerenciar dashboards no sistema.

## 🎯 **Funcionalidades Implementadas**

### 1. **Salvar Dashboard** (`POST /dashboards`)
- ✅ Envio de JSON com configuração dos widgets
- ✅ Metadados do dashboard (nome, descrição, configurações)
- ✅ Opções de compartilhamento (público/privado)
- ✅ Lista de usuários para compartilhamento específico

### 2. **Exportar/Compartilhar**
- ✅ Geração de links de compartilhamento com token
- ✅ URLs públicas para dashboards compartilhados
- ✅ Exportação de configuração em JSON
- ✅ Funcionalidade de cópia para clipboard

### 3. **Gerenciamento de Dashboards**
- ✅ Listagem de dashboards salvos
- ✅ Edição de dashboards existentes
- ✅ Duplicação de dashboards
- ✅ Exclusão de dashboards

## 📁 **Arquivos Criados**

### **Tipos TypeScript**
```typescript
// src/types/dashboard.ts
interface WidgetConfig {
  id: string;
  type: 'chart' | 'kpi' | 'table';
  metric: string;
  position: { x: number; y: number; width: number; height: number };
  filters?: Record<string, any>;
  // ...
}

interface DashboardConfig {
  name: string;
  description?: string;
  widgets: WidgetConfig[];
  layout: { columns: number; rows: number };
  settings: { autoRefresh?: boolean; isPublic?: boolean };
  // ...
}
```

### **Serviço de Dashboard**
```typescript
// src/services/dashboardService.ts
class DashboardService {
  async saveDashboard(data: SaveDashboardRequest): Promise<SaveDashboardResponse>
  async updateDashboard(id: string, data: Partial<SaveDashboardRequest>): Promise<SaveDashboardResponse>
  async getDashboards(): Promise<SaveDashboardResponse[]>
  async shareDashboard(id: string, options: ShareOptions): Promise<ShareData>
  async exportDashboard(id: string): Promise<DashboardConfig>
  // ...
}
```

### **Hook Personalizado**
```typescript
// src/hooks/useDashboard.ts
const {
  loading, error, dashboards, currentDashboard,
  saveDashboard, updateDashboard, loadDashboards,
  shareDashboard, exportDashboard, importDashboard
} = useDashboard();
```

### **Componentes React**
- **`SaveDashboardModal`** - Modal para salvar/editar dashboards
- **`DashboardList`** - Lista de dashboards salvos com ações
- **`DashboardCanvas`** - Canvas atualizado com funcionalidades de salvar

## 🚀 **Como Usar**

### **1. Salvar Dashboard**
```tsx
import { DashboardCanvas, SaveDashboardModal } from './components';

const MyApp = () => {
  const [widgets, setWidgets] = useState([]);
  const [showSaveModal, setShowSaveModal] = useState(false);

  return (
    <>
      <DashboardCanvas
        widgets={widgets}
        onAddWidget={setWidgets}
        onDashboardSaved={(id) => console.log('Saved:', id)}
      />
      
      <SaveDashboardModal
        isOpen={showSaveModal}
        widgets={widgets}
        onClose={() => setShowSaveModal(false)}
        onSaved={(id) => console.log('Dashboard saved:', id)}
      />
    </>
  );
};
```

### **2. Payload JSON enviado para Backend**
```json
{
  "name": "Dashboard de Vendas",
  "description": "Análise de performance de vendas",
  "config": {
    "name": "Dashboard de Vendas",
    "widgets": [
      {
        "id": "widget-1",
        "type": "chart",
        "metric": "top-products",
        "position": { "x": 0, "y": 0, "width": 400, "height": 300 },
        "chartType": "bar",
        "filters": { "channel": "online", "limit": 10 },
        "startDate": "2024-01-01",
        "endDate": "2024-12-31"
      }
    ],
    "layout": { "columns": 12, "rows": 8 },
    "settings": {
      "autoRefresh": true,
      "refreshInterval": 300,
      "isPublic": false
    }
  },
  "is_public": false,
  "shared_with": ["usuario@empresa.com"]
}
```

### **3. Resposta do Backend**
```json
{
  "id": "dashboard-123",
  "name": "Dashboard de Vendas",
  "config": { /* configuração completa */ },
  "share_token": "abc123def456",
  "public_url": "https://app.com/shared/abc123def456",
  "created_at": "2024-10-29T10:00:00Z",
  "updated_at": "2024-10-29T10:00:00Z",
  "created_by": "user@empresa.com"
}
```

## 🔗 **Endpoints Necessários no Backend**

### **Dashboard CRUD**
- `POST /dashboards` - Criar novo dashboard
- `PUT /dashboards/:id` - Atualizar dashboard
- `GET /dashboards` - Listar dashboards do usuário
- `GET /dashboards/:id` - Obter dashboard específico
- `DELETE /dashboards/:id` - Excluir dashboard

### **Compartilhamento**
- `POST /dashboards/:id/share` - Gerar link de compartilhamento
- `GET /dashboards/shared/:token` - Acessar dashboard compartilhado
- `GET /dashboards/:id/export` - Exportar configuração

## 🎨 **Funcionalidades do Modal**

### **Salvar Dashboard**
- Campo nome (obrigatório)
- Campo descrição (opcional)
- Checkbox para dashboard público
- Lista de emails para compartilhamento
- Validação de configuração

### **Compartilhamento**
- Geração automática de tokens únicos
- URLs públicas para acesso direto
- Cópia de links para clipboard
- Controle de expiração (opcional)

### **Exportação**
- Download de arquivo JSON
- Configuração completa do dashboard
- Metadados incluídos
- Formato padronizado para importação

## 📊 **Exemplo Completo de Uso**

```tsx
import React, { useState } from 'react';
import { 
  DashboardCanvas, 
  SaveDashboardModal,
  DashboardList 
} from './components';
import { useDashboard } from './hooks/useDashboard';

const DashboardApp = () => {
  const [widgets, setWidgets] = useState([]);
  const [showSaveModal, setShowSaveModal] = useState(false);
  const [currentDashboard, setCurrentDashboard] = useState(null);
  
  const { loadDashboard } = useDashboard();

  const handleSaveDashboard = (dashboardId) => {
    console.log('Dashboard salvo:', dashboardId);
    setShowSaveModal(false);
    // Recarregar dashboard ou atualizar estado
  };

  const handleSelectDashboard = async (dashboardId) => {
    const dashboard = await loadDashboard(dashboardId);
    setCurrentDashboard(dashboard);
    setWidgets(dashboard.config.widgets);
  };

  return (
    <div className="h-screen flex">
      {/* Sidebar com lista de dashboards */}
      <div className="w-80 bg-white border-r">
        <DashboardList
          onSelectDashboard={handleSelectDashboard}
          onEditDashboard={(id) => {
            handleSelectDashboard(id);
            setShowSaveModal(true);
          }}
        />
      </div>

      {/* Canvas principal */}
      <DashboardCanvas
        widgets={widgets}
        currentDashboard={currentDashboard}
        onAddWidget={(widget) => setWidgets([...widgets, widget])}
        onRemoveWidget={(id) => setWidgets(widgets.filter(w => w.id !== id))}
        onUpdateWidget={(id, updates) => {
          setWidgets(widgets.map(w => w.id === id ? { ...w, ...updates } : w));
        }}
        onDashboardSaved={handleSaveDashboard}
      />

      {/* Modal de salvar */}
      <SaveDashboardModal
        isOpen={showSaveModal}
        widgets={widgets}
        dashboardConfig={currentDashboard}
        onClose={() => setShowSaveModal(false)}
        onSaved={handleSaveDashboard}
      />
    </div>
  );
};

export default DashboardApp;
```

## 🔧 **Configuração no Backend**

### **Modelo de Dados Sugerido**
```sql
CREATE TABLE dashboards (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  config JSONB NOT NULL,
  is_public BOOLEAN DEFAULT FALSE,
  share_token VARCHAR(255) UNIQUE,
  created_by VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dashboard_shares (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  dashboard_id UUID REFERENCES dashboards(id) ON DELETE CASCADE,
  shared_with VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **Endpoint de Exemplo (Node.js/Express)**
```javascript
// POST /dashboards
app.post('/dashboards', async (req, res) => {
  const { name, description, config, is_public, shared_with } = req.body;
  
  // Validar configuração
  const validation = validateDashboardConfig(config);
  if (!validation.isValid) {
    return res.status(400).json({ errors: validation.errors });
  }

  // Salvar no banco
  const dashboard = await Dashboard.create({
    name,
    description,
    config,
    is_public,
    share_token: generateUniqueToken(),
    created_by: req.user.email
  });

  // Compartilhamentos específicos
  if (shared_with && shared_with.length > 0) {
    await Promise.all(
      shared_with.map(email => 
        DashboardShare.create({
          dashboard_id: dashboard.id,
          shared_with: email
        })
      )
    );
  }

  res.json({
    id: dashboard.id,
    name: dashboard.name,
    config: dashboard.config,
    share_token: dashboard.share_token,
    public_url: `${BASE_URL}/shared/${dashboard.share_token}`,
    created_at: dashboard.created_at,
    updated_at: dashboard.updated_at,
    created_by: dashboard.created_by
  });
});
```

## ✅ **Status da Implementação**

- ✅ **Tipos TypeScript** - Completo
- ✅ **Serviço de Dashboard** - Completo  
- ✅ **Hook personalizado** - Completo
- ✅ **Modal de salvar** - Completo
- ✅ **Lista de dashboards** - Completo
- ✅ **Canvas atualizado** - Completo
- ✅ **Exportação JSON** - Completo
- ✅ **Compartilhamento** - Completo
- ⏳ **Integração Backend** - Aguardando implementação

A funcionalidade está pronta para ser integrada ao backend seguindo a especificação do endpoint `POST /dashboards` solicitado! 🚀