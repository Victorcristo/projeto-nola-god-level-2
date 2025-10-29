import { LogOut, User, Search } from 'lucide-react';
import React from 'react';
import { Navigate } from 'react-router-dom';
import Sidebar from '@/components/Sidebar';
import DashboardCanvas from '@/components/DashboardCanvas';
import { useAuth, useDashboard } from '@/hooks';

const DashboardBuilder: React.FC = () => {
  const { user, logout, isAuthenticated } = useAuth();
  const {
    widgets,
    addWidget,
    removeWidget,
  } = useDashboard();

  // Redirect to login if not authenticated
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  const handleLogout = async () => {
    await logout();
  };

  return (
    <div className="h-screen bg-gray-100 flex flex-col overflow-hidden">
      {/* Top Navigation */}
      <nav className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold text-primary-600">Nola Dashboard</h1>
            <div className="hidden md:flex items-center space-x-2 bg-gray-50 rounded-lg px-3 py-2">
              <Search className="w-4 h-4 text-gray-400" />
              <input
                type="text"
                placeholder="Pesquisar widgets..."
                className="bg-transparent border-none outline-none text-sm text-gray-600 placeholder-gray-400"
              />
            </div>
          </div>

          <div className="flex items-center space-x-4">

            <div className="flex items-center space-x-3">
              <div className="hidden md:block text-right">
                <p className="text-base font-semibold text-gray-900 font-inter">{user?.name}</p>
                <p className="text-xs text-gray-400 font-inter">{user?.email}</p>
              </div>
              <div className="flex items-center space-x-2">
                {user?.avatar ? (
                  <img
                    src={user.avatar}
                    alt={user.name}
                    className="w-10 h-10 rounded-full border-2 border-[#FFB3B3] shadow-sm"
                  />
                ) : (
                  <div className="w-10 h-10 bg-[#FFB3B3] rounded-full flex items-center justify-center">
                    <User className="w-5 h-5 text-white" />
                  </div>
                )}
                <button
                  onClick={handleLogout}
                  className="p-2 text-[#FF6B6B] hover:bg-[#ffeaea] rounded-full transition-colors"
                  title="Logout"
                >
                  <LogOut className="w-5 h-5" />
                </button>
              </div>
            </div>
            <div className="flex gap-3 ml-6">
              <button className="flex items-center gap-2 px-5 py-2 rounded-xl border border-[#FF6B6B] bg-white text-[#FF6B6B] font-semibold shadow hover:shadow-md hover:bg-[#FFF0F0] transition-all duration-150">
                <span className="inline-block"><svg xmlns='http://www.w3.org/2000/svg' className='w-5 h-5' fill='none' viewBox='0 0 24 24' stroke='currentColor'><rect x='3' y='3' width='18' height='18' rx='2' strokeWidth='2'/><path d='M9 9h6v6H9z' strokeWidth='2'/></svg></span>
                <span className="font-inter">Salvar</span>
              </button>
              <button className="flex items-center gap-2 px-5 py-2 rounded-xl border border-[#FFB3B3] bg-[#FFF0F0] text-[#FFB3B3] font-semibold shadow cursor-not-allowed opacity-60" disabled>
                <span className="inline-block"><svg xmlns='http://www.w3.org/2000/svg' className='w-5 h-5' fill='none' viewBox='0 0 24 24' stroke='currentColor'><path d='M17 8.5a5.5 5.5 0 0 0-11 0c0 2.5 2.5 4.5 5.5 4.5s5.5-2 5.5-4.5z' strokeWidth='2'/><path d='M12 13v5m0 0l-2-2m2 2l2-2' strokeWidth='2'/></svg></span>
                <span className="font-inter">Compartilhar</span>
              </button>
              <button className="flex items-center gap-2 px-5 py-2 rounded-xl border border-[#FF6B6B] bg-white text-[#FF6B6B] font-semibold shadow hover:shadow-md hover:bg-[#FFF0F0] transition-all duration-150">
                <span className="inline-block"><svg xmlns='http://www.w3.org/2000/svg' className='w-5 h-5' fill='none' viewBox='0 0 24 24' stroke='currentColor'><path d='M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2' strokeWidth='2'/><path d='M7 10l5 5m0 0l5-5m-5 5V4' strokeWidth='2'/></svg></span>
                <span className="font-inter">Exportar JSON</span>
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar */}
        <Sidebar />
        {/* Painel central com grid fluido e responsivo */}
        <div className="flex-1 flex flex-col min-h-0">
          <DashboardCanvas
            widgets={widgets}
            onAddWidget={addWidget}
            onRemoveWidget={removeWidget}
          />
        </div>
      </div>

      {/* Status Bar */}
      <div className="bg-gray-800 text-gray-300 px-6 py-2 text-xs flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <span>Status: Conectado</span>
          <span>•</span>
          <span>Última atualização: {new Date().toLocaleTimeString('pt-BR')}</span>
        </div>
        <div className="flex items-center space-x-4">
          <span>Widgets: {widgets.length}</span>
          <span>•</span>
          <span>Versão: 1.0.0</span>
        </div>
      </div>
    </div>
  );
};

export default DashboardBuilder;