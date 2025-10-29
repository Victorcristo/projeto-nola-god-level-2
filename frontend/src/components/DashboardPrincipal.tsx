import React from "react";
import {
  DollarSign,
  ShoppingCart,
  Users,
  TrendingUp,
  TrendingDown,
  Share2,
  Plus,
} from "lucide-react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
} from "recharts";

// Dados mockados
const metricCards = [
  {
    title: "Receita Total",
    value: "R$ 245.780",
    change: 12.5,
    icon: <DollarSign className="w-5 h-5 text-gray-400" />,
  },
  {
    title: "Pedidos",
    value: "1.320",
    change: -3.2,
    icon: <ShoppingCart className="w-5 h-5 text-gray-400" />,
  },
  {
    title: "Clientes",
    value: "890",
    change: 5.8,
    icon: <Users className="w-5 h-5 text-gray-400" />,
  },
  {
    title: "Ticket Médio",
    value: "R$ 186,20",
    change: 2.1,
    icon: <DollarSign className="w-5 h-5 text-gray-400" />,
  },
];

const receitaMensal = [
  { mes: "Jan", receita: 32000 },
  { mes: "Fev", receita: 37000 },
  { mes: "Mar", receita: 41000 },
  { mes: "Abr", receita: 45000 },
  { mes: "Mai", receita: 48000 },
  { mes: "Jun", receita: 52000 },
  { mes: "Jul", receita: 56000 },
  { mes: "Ago", receita: 60000 },
  { mes: "Set", receita: 63000 },
  { mes: "Out", receita: 67000 },
  { mes: "Nov", receita: 71000 },
  { mes: "Dez", receita: 75000 },
];

const pedidosPorDia = [
  { dia: "Seg", pedidos: 180 },
  { dia: "Ter", pedidos: 210 },
  { dia: "Qua", pedidos: 195 },
  { dia: "Qui", pedidos: 220 },
  { dia: "Sex", pedidos: 250 },
  { dia: "Sáb", pedidos: 300 },
  { dia: "Dom", pedidos: 170 },
];

const produtosMaisVendidos = [
  { produto: "iPhone 15 Pro", vendas: 156 },
  { produto: "Samsung Galaxy X1", vendas: 134 },
  { produto: "Notebook Dell", vendas: 120 },
  { produto: "Smart TV LG", vendas: 110 },
  { produto: "Headphone Sony", vendas: 98 },
  { produto: "Echo Dot", vendas: 87 },
  { produto: "Monitor LG", vendas: 80 },
  { produto: "Teclado Logitech", vendas: 75 },
];

// Card genérico
const Card = ({ title, children, legend }: { title: string; children: React.ReactNode; legend?: string }) => (
  <div className="bg-white rounded-2xl shadow-sm p-6 font-inter flex flex-col">
    <div className="font-semibold text-gray-900 text-lg mb-2">{title}</div>
    <div className="flex-1">{children}</div>
    {legend && <div className="text-xs text-gray-500 mt-3">{legend}</div>}
  </div>
);

const DashboardPrincipal: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 font-inter p-6">
      {/* Cabeçalho */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between mb-8 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard Principal</h1>
          <p className="text-gray-500 mt-1">Visão geral das suas vendas e métricas</p>
        </div>
        <div className="flex gap-2">
          <button className="inline-flex items-center gap-2 bg-primary-600 text-white px-4 py-2 rounded-lg shadow-sm hover:bg-primary-700 transition">
            <Plus className="w-4 h-4" />
            Criar Dashboard
          </button>
          <button className="inline-flex items-center gap-2 bg-gray-100 text-gray-700 px-4 py-2 rounded-lg shadow-sm hover:bg-gray-200 transition">
            <Share2 className="w-4 h-4" />
            Compartilhar
          </button>
        </div>
      </div>

      {/* Grid principal */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Cards de métricas */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-6 lg:col-span-2">
          {metricCards.map((card, idx) => {
            const isUp = card.change >= 0;
            return (
              <Card key={card.title} title={card.title}>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-3xl font-bold text-gray-900">{card.value}</span>
                  {card.icon}
                </div>
                <div className="flex items-center gap-2">
                  {isUp ? (
                    <TrendingUp className="w-4 h-4 text-[#10B981]" />
                  ) : (
                    <TrendingDown className="w-4 h-4 text-[#EF4444]" />
                  )}
                  <span className={`font-medium ${isUp ? 'text-[#10B981]' : 'text-[#EF4444]'}`}>
                    {isUp ? '+' : '-'}
                    {Math.abs(card.change)}%
                  </span>
                  <span className="text-xs text-gray-500 ml-2">vs. mês anterior</span>
                </div>
              </Card>
            );
          })}
        </div>

        {/* Gráfico de linha: Receita Mensal */}
        <Card title="Receita Mensal" legend="Receita acumulada ao longo dos meses">
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={receitaMensal}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="mes" />
              <YAxis />
              <Tooltip formatter={(value: number) => [`R$ ${value.toLocaleString('pt-BR')}`, 'Receita']} />
              <Line type="monotone" dataKey="receita" stroke="#10B981" strokeWidth={3} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Card>

        {/* Gráfico de barras verticais: Pedidos por Dia */}
        <Card title="Pedidos por Dia" legend="Última semana">
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={pedidosPorDia}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="dia" />
              <YAxis />
              <Tooltip formatter={(value: number) => [`${value}`, 'Pedidos']} />
              <Bar dataKey="pedidos" fill="#3B82F6" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Gráfico de barras horizontais: Produtos Mais Vendidos */}
        <Card title="Produtos Mais Vendidos" legend="Top 8 produtos">
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={produtosMaisVendidos} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="produto" type="category" width={120} />
              <Tooltip formatter={(value: number) => [`${value}`, 'Vendas']} />
              <Bar dataKey="vendas" fill="#F59E0B" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      </div>
    </div>
  );
};

export default DashboardPrincipal;
