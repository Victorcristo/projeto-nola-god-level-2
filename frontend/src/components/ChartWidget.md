# ChartWidget Component

Componente React para visualização de dados analíticos com integração aos endpoints do backend. Utiliza a biblioteca Recharts para renderização de gráficos interativos.

## 📋 Características

- ✅ **Múltiplos tipos de gráfico**: Barras e linhas
- ✅ **Integração com API**: Conecta automaticamente aos endpoints de analytics
- ✅ **Estados gerenciados**: Loading, erro e dados vazios
- ✅ **Tooltips personalizados**: Formatação específica por métrica
- ✅ **Responsivo**: Adapta-se a diferentes tamanhos de tela
- ✅ **Insights automáticos**: Análises dinâmicas dos dados
- ✅ **Controles interativos**: Alternância de tipos e refresh manual

## 🚀 Como usar

### Importação
```typescript
import ChartWidget from './components/ChartWidget';
```

### Uso básico
```tsx
<ChartWidget
  metric="top-products"
  startDate="2024-01-01"
  endDate="2024-12-31"
  chartType="bar"
  height={300}
/>
```

## 📊 Props

| Prop | Tipo | Obrigatório | Default | Descrição |
|------|------|-------------|---------|-----------|
| `metric` | `'top-products' \| 'delivery-time' \| 'inactive-customers' \| 'sales-trends'` | ✅ | - | Define qual endpoint da API será chamado |
| `startDate` | `string` | ❌ | - | Data inicial para filtro (formato: YYYY-MM-DD) |
| `endDate` | `string` | ❌ | - | Data final para filtro (formato: YYYY-MM-DD) |
| `filters` | `Record<string, any>` | ❌ | `{}` | Filtros específicos por métrica |
| `chartType` | `'bar' \| 'line'` | ❌ | `'bar'` | Tipo do gráfico |
| `title` | `string` | ❌ | - | Título customizado (usa título padrão se não informado) |
| `height` | `number` | ❌ | `300` | Altura do gráfico em pixels |

## 🎯 Métricas disponíveis

### 1. Top Products (`top-products`)
Analisa os produtos com maior receita.

**Endpoint**: `/analytics/top-products`

**Filtros específicos**:
```typescript
{
  channel?: string,     // Canal de vendas
  store_id?: number,    // ID da loja
  limit?: number        // Número máximo de produtos
}
```

**Exemplo**:
```tsx
<ChartWidget
  metric="top-products"
  startDate="2024-01-01"
  endDate="2024-12-31"
  filters={{
    channel: "online",
    limit: 10
  }}
  chartType="bar"
/>
```

### 2. Delivery Time (`delivery-time`)
Analisa tempos de entrega por região.

**Endpoint**: `/analytics/delivery-time`

**Filtros específicos**:
```typescript
{
  region_type?: 'city' | 'state',  // Tipo de região
  min_deliveries?: number          // Mínimo de entregas para análise
}
```

**Exemplo**:
```tsx
<ChartWidget
  metric="delivery-time"
  startDate="2024-10-01"
  endDate="2024-10-31"
  filters={{
    region_type: "city",
    min_deliveries: 5
  }}
  chartType="bar"
/>
```

### 3. Sales Trends (`sales-trends`)
Analisa tendências de vendas ao longo do tempo.

**Endpoint**: `/analytics/sales-trends`

**Filtros específicos**:
```typescript
{
  channel?: string  // Canal de vendas para filtrar
}
```

**Exemplo**:
```tsx
<ChartWidget
  metric="sales-trends"
  startDate="2024-09-01"
  endDate="2024-10-31"
  filters={{
    channel: "all"
  }}
  chartType="line"
/>
```

### 4. Inactive Customers (`inactive-customers`)
Analisa distribuição de clientes inativos por segmento.

**Endpoint**: `/analytics/inactive-customers`

**Filtros específicos**:
```typescript
{
  min_orders?: number,      // Mínimo de pedidos para considerar
  days_inactive?: number,   // Dias de inatividade
  limit?: number           // Máximo de clientes
}
```

**Exemplo**:
```tsx
<ChartWidget
  metric="inactive-customers"
  filters={{
    min_orders: 3,
    days_inactive: 30,
    limit: 50
  }}
  chartType="bar"
/>
```

## 🎨 Funcionalidades

### Controles de Gráfico
- **Alternância de tipo**: Botões para alternar entre gráfico de barras e linhas
- **Refresh manual**: Botão para recarregar dados
- **Título dinâmico**: Títulos específicos por métrica

### Estados do Componente

#### Loading
Exibe spinner e mensagem "Carregando dados..." durante chamadas à API.

#### Erro
Mostra ícone de alerta, mensagem de erro e botão "Tentar novamente".

#### Sem dados
Apresenta ícone de gráfico, mensagem "Nenhum dado encontrado" e sugestão para ajustar filtros.

### Tooltips Personalizados
Cada métrica possui formatação específica:
- **top-products**: Mostra receita em R$, número de pedidos e quantidade
- **delivery-time**: Exibe tempo em dias e número de entregas
- **sales-trends**: Apresenta receita em R$ e número de pedidos

### Estatísticas Resumidas
Cards com métricas principais exibidos acima do gráfico:
- **top-products**: Produtos analisados
- **delivery-time**: Total de entregas e média geral
- **sales-trends**: Receita total do período

### Insights Automáticos
Box de insights com análises dos dados:
- **top-products**: Destaca produto com maior receita
- **delivery-time**: Identifica região com menor tempo de entrega
- **sales-trends**: Indica tendência de crescimento ou queda

## 🔧 Configuração técnica

### Dependências
- `react` - Framework principal
- `recharts` - Biblioteca de gráficos
- `typescript` - Tipagem estática

### Estrutura de dados
O componente espera dados da API no formato:
```typescript
{
  data: Array<{
    name: string,
    value: number,
    [key: string]: any
  }>,
  // Metadados específicos por endpoint...
}
```

### Formatação
- **Moeda**: Formatada em Real brasileiro (R$)
- **Números**: Formatação com separadores de milhares
- **Datas**: Formato brasileiro (DD/MM/AAAA)

## 🎯 Exemplos de integração

### Em um Dashboard
```tsx
const Dashboard = () => {
  const [dateRange, setDateRange] = useState({
    start: '2024-01-01',
    end: '2024-12-31'
  });

  return (
    <div className="grid grid-cols-2 gap-6">
      <ChartWidget
        metric="top-products"
        startDate={dateRange.start}
        endDate={dateRange.end}
        chartType="bar"
      />
      <ChartWidget
        metric="sales-trends"
        startDate={dateRange.start}
        endDate={dateRange.end}
        chartType="line"
      />
    </div>
  );
};
```

### Com filtros dinâmicos
```tsx
const AnalyticsPage = () => {
  const [channel, setChannel] = useState('all');
  
  return (
    <ChartWidget
      metric="top-products"
      filters={{ channel: channel !== 'all' ? channel : undefined }}
      title={`Top Produtos - ${channel === 'all' ? 'Todos os canais' : channel}`}
    />
  );
};
```

## 🐛 Tratamento de erros

O componente trata automaticamente:
- **Erro de rede**: Exibe mensagem e botão de retry
- **Dados vazios**: Mostra estado de "sem dados"
- **Timeout**: Apresenta erro de conexão

## 📱 Responsividade

- Gráficos adaptam largura automaticamente
- Labels rotacionam em telas menores
- Altura configurável via props
- Layout flexível para diferentes resoluções