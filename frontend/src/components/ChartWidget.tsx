import React, { useState, useMemo } from 'react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend
} from 'recharts';

interface ChartWidgetProps {
  metric: 'top-products' | 'delivery-time' | 'inactive-customers' | 'sales-trends';
  startDate?: string;
  endDate?: string;
  filters?: Record<string, any>;
  chartType?: 'bar' | 'line';
  title?: string;
  height?: number;
}

interface ChartDataPoint {
  name: string;
  value: number;
  [key: string]: any;
}

const ChartWidget: React.FC<ChartWidgetProps> = ({
  metric,
  startDate,
  endDate,
  filters = {},
  chartType = 'bar',
  title,
  height = 300
}) => {
  const [selectedChartType, setSelectedChartType] = useState(chartType);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<any>(null);

  // Simulate API call
  const fetchData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // Simulate API endpoint call
  // const endpoint = `/analytics/${metric}`; // variável não utilizada
      const params = new URLSearchParams();
      
      if (startDate) params.append('start_date', startDate);
      if (endDate) params.append('end_date', endDate);
      
      // Add filters to params
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params.append(key, String(value));
        }
      });

      // Mock API response
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Generate mock data based on metric
      const mockData = generateMockData(metric);
      setData(mockData);
      
    } catch (err) {
      setError('Erro ao carregar dados');
    } finally {
      setLoading(false);
    }
  };

  // Generate mock data for different metrics
  const generateMockData = (metricType: string): ChartDataPoint[] => {
    switch (metricType) {
      case 'top-products':
        return [
          { name: 'Produto A', value: 150000, orders: 120, quantity: 450 },
          { name: 'Produto B', value: 125000, orders: 98, quantity: 380 },
          { name: 'Produto C', value: 98000, orders: 85, quantity: 320 },
          { name: 'Produto D', value: 87000, orders: 76, quantity: 290 },
          { name: 'Produto E', value: 65000, orders: 65, quantity: 240 }
        ];
      
      case 'delivery-time':
        return [
          { name: 'São Paulo', value: 2.5, deliveries: 1250, min: 1, max: 5 },
          { name: 'Rio de Janeiro', value: 3.2, deliveries: 980, min: 2, max: 6 },
          { name: 'Belo Horizonte', value: 4.1, deliveries: 650, min: 2, max: 8 },
          { name: 'Brasília', value: 3.8, deliveries: 450, min: 2, max: 7 },
          { name: 'Salvador', value: 4.5, deliveries: 380, min: 3, max: 9 }
        ];
      
      case 'sales-trends':
        const dates = [];
        for (let i = 30; i >= 0; i--) {
          const date = new Date();
          date.setDate(date.getDate() - i);
          dates.push({
            name: date.toLocaleDateString('pt-BR'),
            value: Math.floor(Math.random() * 50000) + 20000,
            orders: Math.floor(Math.random() * 100) + 50,
            date: date.toISOString().split('T')[0]
          });
        }
        return dates;
      
      case 'inactive-customers':
        return [
          { name: 'Premium', value: 45, revenue: 125000 },
          { name: 'Gold', value: 78, revenue: 89000 },
          { name: 'Silver', value: 156, revenue: 45000 },
          { name: 'Bronze', value: 234, revenue: 23000 }
        ];
      
      default:
        return [];
    }
  };

  // Transform data for charts
  const chartData = useMemo(() => {
    if (!data) return [];
    return data;
  }, [data]);

  // Format values for display
  const formatCurrency = (value: number) => 
    new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value);

  const formatNumber = (value: number) => 
    new Intl.NumberFormat('pt-BR').format(value);

  // Custom tooltip formatter
  const formatTooltip = (value: any, name: string) => {
    switch (metric) {
      case 'top-products':
        if (name === 'value') return [formatCurrency(value), 'Receita'];
        if (name === 'orders') return [formatNumber(value), 'Pedidos'];
        break;
      
      case 'delivery-time':
        if (name === 'value') return [`${value} dias`, 'Tempo Médio'];
        if (name === 'deliveries') return [formatNumber(value), 'Entregas'];
        break;
      
      case 'sales-trends':
        if (name === 'value') return [formatCurrency(value), 'Receita'];
        if (name === 'orders') return [formatNumber(value), 'Pedidos'];
        break;
    }
    return [value, name];
  };

  // Get widget title
  const getTitle = () => {
    if (title) return title;
    
    switch (metric) {
      case 'top-products':
        return 'Top Produtos por Receita';
      case 'delivery-time':
        return 'Tempo de Entrega por Região';
      case 'inactive-customers':
        return 'Distribuição de Clientes Inativos';
      case 'sales-trends':
        return 'Tendências de Vendas';
      default:
        return 'Gráfico';
    }
  };

  // Load data on mount
  React.useEffect(() => {
    fetchData();
  }, [metric, startDate, endDate, filters]);

  // Render chart based on type
  const renderChart = () => {
    if (selectedChartType === 'line') {
      return (
        <ResponsiveContainer width="100%" height={height}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis 
              dataKey="name" 
              tick={{ fontSize: 12 }}
              angle={chartData.length > 8 ? -45 : 0}
              textAnchor={chartData.length > 8 ? 'end' : 'middle'}
              height={chartData.length > 8 ? 80 : 60}
            />
            <YAxis tick={{ fontSize: 12 }} />
            <Tooltip formatter={formatTooltip} />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="value" 
              stroke="#FF6B6B" 
              strokeWidth={2}
              dot={{ r: 4 }}
              activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      );
    }

    // Default: Bar chart
    return (
      <ResponsiveContainer width="100%" height={height}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis 
            dataKey="name" 
            tick={{ fontSize: 12 }}
            angle={chartData.length > 6 ? -45 : 0}
            textAnchor={chartData.length > 6 ? 'end' : 'middle'}
            height={chartData.length > 6 ? 80 : 60}
          />
          <YAxis tick={{ fontSize: 12 }} />
          <Tooltip formatter={formatTooltip} />
          <Legend />
          <Bar 
            dataKey="value" 
            fill="#FF6B6B" 
            radius={[4, 4, 0, 0]} 
          />
        </BarChart>
      </ResponsiveContainer>
    );
  };

  // Loading state
  if (loading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center justify-center h-64">
          <div className="flex items-center space-x-2 text-gray-500">
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-primary"></div>
            <span>Carregando dados...</span>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div className="bg-white rounded-lg border border-red-200 p-6">
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="text-red-500 text-6xl mb-4">⚠️</div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Erro ao carregar dados</h3>
            <p className="text-gray-600 mb-4">{error}</p>
            <button
              onClick={fetchData}
              className="px-4 py-2 bg-primary text-white rounded-md hover:bg-primary-dark"
            >
              Tentar novamente
            </button>
          </div>
        </div>
      </div>
    );
  }

  // No data state
  if (!chartData.length) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">{getTitle()}</h3>
        </div>
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="text-gray-400 text-6xl mb-4">📊</div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Nenhum dado encontrado</h3>
            <p className="text-gray-600">Tente ajustar os filtros ou período de data.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        <div className="flex items-center space-x-2">
          <h3 className="text-lg font-semibold text-gray-900">{getTitle()}</h3>
          {startDate && endDate && (
            <div className="flex items-center text-sm text-gray-500">
              <span className="mr-1">📅</span>
              {new Date(startDate).toLocaleDateString('pt-BR')} - {new Date(endDate).toLocaleDateString('pt-BR')}
            </div>
          )}
        </div>
        
        <div className="flex items-center space-x-2">
          {/* Chart type selector */}
          <div className="flex border border-gray-300 rounded-md">
            <button
              onClick={() => setSelectedChartType('bar')}
              className={`p-2 rounded-l-md transition-colors ${
                selectedChartType === 'bar' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-white text-gray-600 hover:bg-gray-50'
              }`}
              title="Gráfico de Barras"
            >
              📊
            </button>
            <button
              onClick={() => setSelectedChartType('line')}
              className={`p-2 rounded-r-md transition-colors ${
                selectedChartType === 'line' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-white text-gray-600 hover:bg-gray-50'
              }`}
              title="Gráfico de Linhas"
            >
              📈
            </button>
          </div>

          {/* Refresh button */}
          <button
            onClick={fetchData}
            className="p-2 rounded-md hover:bg-gray-100 transition-colors"
            title="Atualizar dados"
          >
            �
          </button>
        </div>
      </div>

              {/* Chart content */}
              <div className="p-4">
                {/* Summary stats */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  {metric === 'top-products' && (
                    <div className="text-center">
                      <div className="text-2xl font-bold text-primary">
                        {chartData.length}
                      </div>
                      <div className="text-sm text-gray-600">Produtos Analisados</div>
                    </div>
                  )}
                  {metric === 'delivery-time' && (
                    <React.Fragment>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-primary">
                          {formatNumber(chartData.reduce((sum: number, item: { deliveries?: number }) => sum + (item.deliveries || 0), 0))}
                        </div>
                        <div className="text-sm text-gray-600">Total Entregas</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-green-600">
                          {(chartData.reduce((sum: number, item: { value: number }) => sum + item.value, 0) / chartData.length).toFixed(1)} dias
                        </div>
                        <div className="text-sm text-gray-600">Média Geral</div>
                      </div>
                    </React.Fragment>
                  )}
                  {metric === 'sales-trends' && (
                    <div className="text-center">
                      <div className="text-2xl font-bold text-green-600">
                        {formatCurrency(chartData.reduce((sum: number, item: { value: number }) => sum + item.value, 0))}
                      </div>
                      <div className="text-sm text-gray-600">Receita Total</div>
                    </div>
                  )}
                </div>
      
                {/* Chart */}
                {renderChart()}
      
                {/* Additional insights */}
                {chartData.length > 0 && (
                  <div className="mt-4 p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-start space-x-2">
                      <span className="text-green-600 text-sm">📈</span>
                      <div className="text-sm text-gray-700">
                        {metric === 'top-products' && (
                          <span>
                            <strong>{chartData[0]?.name}</strong> é o produto com maior receita: {formatCurrency(chartData[0]?.value)}
                          </span>
                        )}
                        {metric === 'delivery-time' && (
                          <span>
                            <strong>{chartData.find((item: { value: number; name: string }) => item.value === Math.min(...chartData.map((d: { value: number }) => d.value)))?.name}</strong> tem o menor tempo de entrega
                          </span>
                        )}
                        {metric === 'sales-trends' && chartData.length >= 2 && (
                          <span>
                            Tendência: {chartData[chartData.length - 1]?.value > chartData[chartData.length - 2]?.value ? 'Crescimento' : 'Queda'} na receita recente
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          );
        };
      
        export default ChartWidget;