import React from 'react';
import ChartWidget from './ChartWidget';

const ChartWidgetExample: React.FC = () => {
  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Exemplos de uso do ChartWidget</h1>
      
      {/* Top Products Chart */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h2 className="text-lg font-semibold mb-4">1. Top Produtos por Receita</h2>
        <ChartWidget
          metric="top-products"
          startDate="2024-01-01"
          endDate="2024-12-31"
          filters={{
            channel: "online",
            limit: 10
          }}
          chartType="bar"
          title="Produtos mais vendidos"
          height={350}
        />
      </div>

      {/* Delivery Time Chart */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h2 className="text-lg font-semibold mb-4">2. Tempo de Entrega por Região</h2>
        <ChartWidget
          metric="delivery-time"
          startDate="2024-10-01"
          endDate="2024-10-31"
          filters={{
            region_type: "city",
            min_deliveries: 5
          }}
          chartType="bar"
          title="Análise de tempo de entrega"
          height={300}
        />
      </div>

      {/* Sales Trends Chart */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h2 className="text-lg font-semibold mb-4">3. Tendências de Vendas</h2>
        <ChartWidget
          metric="sales-trends"
          startDate="2024-09-01"
          endDate="2024-10-31"
          filters={{
            channel: "all"
          }}
          chartType="line"
          title="Evolução das vendas"
          height={400}
        />
      </div>

      {/* Inactive Customers */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h2 className="text-lg font-semibold mb-4">4. Clientes Inativos</h2>
        <ChartWidget
          metric="inactive-customers"
          filters={{
            min_orders: 3,
            days_inactive: 30,
            limit: 50
          }}
          chartType="bar"
          title="Segmentação de clientes inativos"
          height={300}
        />
      </div>

      {/* API Integration Example */}
      <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
        <h2 className="text-lg font-semibold mb-4 text-blue-800">📋 Como usar o ChartWidget</h2>
        <div className="text-sm text-blue-700 space-y-2">
          <p><strong>Props principais:</strong></p>
          <ul className="list-disc list-inside space-y-1 ml-4">
            <li><code>metric</code>: Define qual endpoint da API será chamado</li>
            <li><code>startDate/endDate</code>: Filtros de período (opcional)</li>
            <li><code>filters</code>: Filtros específicos por métrica</li>
            <li><code>chartType</code>: 'bar' ou 'line' para tipo do gráfico</li>
            <li><code>title</code>: Título customizado (opcional)</li>
            <li><code>height</code>: Altura do gráfico em pixels</li>
          </ul>
          
          <p className="mt-4"><strong>Endpoints da API integrados:</strong></p>
          <ul className="list-disc list-inside space-y-1 ml-4">
            <li><code>/analytics/top-products</code> - Produtos mais vendidos</li>
            <li><code>/analytics/delivery-time</code> - Tempo de entrega</li>
            <li><code>/analytics/inactive-customers</code> - Clientes inativos</li>
            <li><code>/analytics/sales-trends</code> - Tendências de vendas</li>
          </ul>

          <p className="mt-4"><strong>Funcionalidades:</strong></p>
          <ul className="list-disc list-inside space-y-1 ml-4">
            <li>Alternância entre gráfico de barras e linhas</li>
            <li>Estados de loading, erro e dados vazios</li>
            <li>Tooltips formatados por tipo de métrica</li>
            <li>Estatísticas resumidas por gráfico</li>
            <li>Insights automáticos dos dados</li>
            <li>Atualização manual via botão refresh</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default ChartWidgetExample;