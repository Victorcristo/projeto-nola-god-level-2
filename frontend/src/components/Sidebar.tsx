import React from 'react';
import { 
  BarChart3, 
  PieChart, 
  TrendingUp, 
  Users, 
  ShoppingCart,
  DollarSign,
  Calendar,
  Settings
} from 'lucide-react';

interface SidebarProps {
}

const Sidebar: React.FC = () => {
  const widgetTypes = [
    {
      id: 'top-products',
      name: 'Top Produtos',
      icon: <ShoppingCart className="w-5 h-5" />,
      type: 'chart',
      description: 'Produtos mais vendidos',
      config: {
        title: 'Top Produtos',
        dataSource: 'top-products',
        chartType: 'bar'
      }
    },
    {
      id: 'sales-trends',
      name: 'Tendências de Vendas',
      icon: <TrendingUp className="w-5 h-5" />,
      type: 'chart',
      description: 'Evolução de vendas',
      config: {
        title: 'Tendências de Vendas',
        dataSource: 'sales-trends',
        chartType: 'line'
      }
    },
    {
      id: 'revenue-kpi',
      name: 'Receita Total',
      icon: <DollarSign className="w-5 h-5" />,
      type: 'kpi',
      description: 'KPI de receita',
      config: {
        title: 'Receita Total',
        dataSource: 'revenue-summary',
        format: 'currency'
      }
    },
    {
      id: 'customer-distribution',
      name: 'Distribuição de Clientes',
      icon: <PieChart className="w-5 h-5" />,
      type: 'chart',
      description: 'Segmentação de clientes',
      config: {
        title: 'Distribuição de Clientes',
        dataSource: 'customer-segments',
        chartType: 'pie'
      }
    },
    {
      id: 'delivery-time',
      name: 'Tempo de Entrega',
      icon: <Calendar className="w-5 h-5" />,
      type: 'table',
      description: 'Análise de entrega por região',
      config: {
        title: 'Tempo de Entrega por Região',
        dataSource: 'delivery-time'
      }
    },
    {
      id: 'inactive-customers',
      name: 'Clientes Inativos',
      icon: <Users className="w-5 h-5" />,
      type: 'table',
      description: 'Clientes sem compras recentes',
      config: {
        title: 'Clientes Inativos',
        dataSource: 'inactive-customers'
      }
    },
    {
      id: 'monthly-revenue',
      name: 'Receita Mensal',
      icon: <BarChart3 className="w-5 h-5" />,
      type: 'metric',
      description: 'Comparativo mensal',
      config: {
        title: 'Receita Mensal',
        dataSource: 'monthly-revenue',
        format: 'currency'
      }
    }
  ];

  const handleDragStart = (e: React.DragEvent, widget: any) => {
  // Serializa apenas os dados simples do widget, sem elementos React
  const { id, name, type, description, config } = widget;
  e.dataTransfer.setData('application/json', JSON.stringify({ id, name, type, description, config }));
  e.dataTransfer.effectAllowed = 'copy';
  };

  return (
    <div className="w-80 bg-white border-r border-gray-200 h-full overflow-y-auto">
      <div className="p-6">
        <div className="flex items-center mb-6">
          <Settings className="w-6 h-6 text-primary mr-2" />
          <h2 className="text-lg font-semibold text-primary">Componentes</h2>
        </div>

        <div className="space-y-3">
          {widgetTypes.map((widget) => (
            <div
              key={widget.id}
              draggable
              onDragStart={(e) => handleDragStart(e, widget)}
              className="group p-4 border border-gray-200 rounded-lg cursor-grab hover:border-primary-300 hover:shadow-sm transition-all duration-200 active:cursor-grabbing"
            >
              <div className="flex items-start space-x-3">
                <div className="flex-shrink-0 p-2 bg-primary-light rounded-lg group-hover:bg-primary transition-colors">
                  {widget.icon}
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="text-sm font-medium text-gray-900 truncate">
                    {widget.name}
                  </h3>
                  <p className="text-xs text-gray-500 mt-1">
                    {widget.description}
                  </p>
                  <div className="mt-2">
                    <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-gray-100 text-gray-800">
                      {widget.type}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-8 p-4 bg-gray-50 rounded-lg">
          <h3 className="text-sm font-medium text-gray-900 mb-2">Como usar</h3>
          <ul className="text-xs text-gray-600 space-y-1">
            <li>• Arraste os componentes para o canvas</li>
            <li>• Redimensione conforme necessário</li>
            <li>• Configure os filtros e parâmetros</li>
            <li>• Salve o layout do dashboard</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;