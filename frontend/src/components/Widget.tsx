import React, { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell } from 'recharts';
import { TrendingUp, TrendingDown, DollarSign, Users, ShoppingCart, X, MoreVertical, Maximize2 } from 'lucide-react';
import { useTopProducts, useDeliveryTime, useInactiveCustomers, useSalesTrends } from '@/hooks';

interface WidgetProps {
  id: string;
  type: 'chart' | 'table' | 'kpi' | 'metric';
  config: {
    title: string;
    dataSource: string;
    chartType?: 'bar' | 'line' | 'pie' | 'area';
    format?: 'number' | 'currency' | 'percentage';
  };
  onRemove?: (id: string) => void;
  onEdit?: (id: string) => void;
}

const Widget: React.FC<WidgetProps> = ({ id, type, config, onRemove, onEdit }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  // Mock data for different widget types
  const generateMockData = (dataSource: string) => {
    switch (dataSource) {
      case 'top-products':
        return [
          { name: 'iPhone 15 Pro', value: 2299.99, orders: 156 },
          { name: 'Samsung Galaxy X1', value: 1299.99, orders: 234 },
          { name: 'Notebook Dell', value: 2499.99, orders: 89 },
          { name: 'Smart TV LG', value: 1899.99, orders: 123 },
          { name: 'Headphone Sony', value: 899.99, orders: 167 }
        ];
      case 'sales-trends':
        return [
          { month: 'Jan', revenue: 45000, orders: 120 },
          { month: 'Fev', revenue: 52000, orders: 135 },
          { month: 'Mar', revenue: 48000, orders: 128 },
          { month: 'Abr', revenue: 61000, orders: 156 },
          { month: 'Mai', revenue: 55000, orders: 142 },
          { month: 'Jun', revenue: 67000, orders: 178 }
        ];
      case 'customer-segments':
        return [
          { name: 'VIP', value: 15, count: 45 },
          { name: 'Premium', value: 25, count: 120 },
          { name: 'Regular', value: 35, count: 230 },
          { name: 'Basic', value: 25, count: 180 }
        ];
      default:
        return [];
    }
  };

  const mockData = generateMockData(config.dataSource);

  const renderKPI = () => {
    const kpiData = {
      'revenue-summary': { value: 245780, change: 12.5, label: 'Receita Total' },
      'monthly-revenue': { value: 67000, change: -3.2, label: 'Receita Mensal' }
    };

    const data = kpiData[config.dataSource as keyof typeof kpiData] || kpiData['revenue-summary'];
    const isPositive = data.change >= 0;

    return (
      <div className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">{config.title}</h3>
          <DollarSign className="w-8 h-8 text-primary-600" />
        </div>
        <div className="space-y-2">
          <div className="text-3xl font-bold text-gray-900">
            {config.format === 'currency' ? 
              `R$ ${data.value.toLocaleString('pt-BR')}` : 
              data.value.toLocaleString('pt-BR')
            }
          </div>
          <div className={`flex items-center text-sm ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
            {isPositive ? <TrendingUp className="w-4 h-4 mr-1" /> : <TrendingDown className="w-4 h-4 mr-1" />}
            {Math.abs(data.change)}% vs mês anterior
          </div>
        </div>
      </div>
    );
  };

  const renderChart = () => {
    const colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6'];

    switch (config.chartType) {
      case 'line':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={mockData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip formatter={(value, name) => [
                config.format === 'currency' ? `R$ ${value}` : value,
                name === 'revenue' ? 'Receita' : 'Pedidos'
              ]} />
              <Line type="monotone" dataKey="revenue" stroke="#3B82F6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        );
      
      case 'pie':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={mockData}
                cx="50%"
                cy="50%"
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
                label={({ name, value }) => `${name}: ${value}%`}
              >
                {mockData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        );
      
      default: // bar
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={mockData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip formatter={(value) => [
                config.format === 'currency' ? `R$ ${value}` : value,
                'Valor'
              ]} />
              <Bar dataKey="value" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        );
    }
  };

  const renderTable = () => {
    const tableData = config.dataSource === 'delivery-time' ? [
      { region: 'São Paulo', deliveries: 1250, avgDays: 2.3, minDays: 1, maxDays: 5 },
      { region: 'Rio de Janeiro', deliveries: 890, avgDays: 2.8, minDays: 1, maxDays: 6 },
      { region: 'Belo Horizonte', deliveries: 567, avgDays: 3.1, minDays: 2, maxDays: 7 },
      { region: 'Brasília', deliveries: 423, avgDays: 2.5, minDays: 1, maxDays: 5 }
    ] : [
      { customer: 'João Silva', segment: 'VIP', lastOrder: '2024-08-15', totalSpent: 15750 },
      { customer: 'Maria Santos', segment: 'Premium', lastOrder: '2024-09-01', totalSpent: 8920 },
      { customer: 'Pedro Costa', segment: 'Regular', lastOrder: '2024-07-22', totalSpent: 3450 },
      { customer: 'Ana Lima', segment: 'VIP', lastOrder: '2024-08-30', totalSpent: 12340 }
    ];

    return (
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              {config.dataSource === 'delivery-time' ? (
                <>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Região</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Entregas</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Média (dias)</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Mín/Máx</th>
                </>
              ) : (
                <>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Cliente</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Segmento</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Último Pedido</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total Gasto</th>
                </>
              )}
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {tableData.map((row, index) => (
              <tr key={index} className="hover:bg-gray-50">
                {config.dataSource === 'delivery-time' ? (
                  <>
                    <td className="px-4 py-3 text-sm font-medium text-gray-900">{(row as any).region}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">{(row as any).deliveries}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">{(row as any).avgDays}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">{(row as any).minDays}-{(row as any).maxDays}</td>
                  </>
                ) : (
                  <>
                    <td className="px-4 py-3 text-sm font-medium text-gray-900">{(row as any).customer}</td>
                    <td className="px-4 py-3 text-sm">
                      <span className={`inline-flex px-2 py-1 text-xs rounded-full ${
                        (row as any).segment === 'VIP' ? 'bg-purple-100 text-purple-800' :
                        (row as any).segment === 'Premium' ? 'bg-blue-100 text-blue-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {(row as any).segment}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-500">{(row as any).lastOrder}</td>
                    <td className="px-4 py-3 text-sm text-gray-500">R$ {(row as any).totalSpent.toLocaleString('pt-BR')}</td>
                  </>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  return (
    <div className="widget-container bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900">{config.title}</h3>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1 rounded-md hover:bg-gray-100 transition-colors"
          >
            <Maximize2 className="w-4 h-4 text-gray-500" />
          </button>
          <button
            onClick={() => onEdit?.(id)}
            className="p-1 rounded-md hover:bg-gray-100 transition-colors"
          >
            <MoreVertical className="w-4 h-4 text-gray-500" />
          </button>
          <button
            onClick={() => onRemove?.(id)}
            className="p-1 rounded-md hover:bg-gray-100 transition-colors"
          >
            <X className="w-4 h-4 text-gray-500" />
          </button>
        </div>
      </div>

      {/* Content */}
      <div className={isExpanded ? 'fixed inset-0 z-50 bg-white' : ''}>
        {isExpanded && (
          <div className="flex items-center justify-between p-4 border-b border-gray-200">
            <h2 className="text-xl font-bold text-gray-900">{config.title}</h2>
            <button
              onClick={() => setIsExpanded(false)}
              className="p-2 rounded-md hover:bg-gray-100 transition-colors"
            >
              <X className="w-5 h-5 text-gray-500" />
            </button>
          </div>
        )}
        
        <div className={isExpanded ? 'p-6 h-full overflow-auto' : ''}>
          {type === 'kpi' && renderKPI()}
          {type === 'chart' && (
            <div className="p-4">
              {renderChart()}
            </div>
          )}
          {type === 'table' && (
            <div className="p-4">
              {renderTable()}
            </div>
          )}
          {type === 'metric' && renderKPI()}
        </div>
      </div>
    </div>
  );
};

export default Widget;