import React from 'react';
import { Navigate } from 'react-router-dom';
import { LogOut, User, Bell, Search } from 'lucide-react';
import Sidebar from '@/components/Sidebar';
import DashboardCanvas from '@/components/DashboardCanvas';
import { useAuth, useDashboard } from '@/hooks';

const DashboardBuilder: React.FC = () => {
  const { user, logout, isAuthenticated } = useAuth();
  const {
    widgets,
    addWidget,
    removeWidget,
    updateWidget,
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
            <button className="relative p-2 text-gray-400 hover:text-gray-600 transition-colors">
              <Bell className="w-5 h-5" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
            </button>

            <div className="flex items-center space-x-3">
              <div className="hidden md:block text-right">
                <p className="text-sm font-medium text-gray-900">{user?.name}</p>
                <p className="text-xs text-gray-500">{user?.email}</p>
              </div>
              
              <div className="flex items-center space-x-2">
                {user?.avatar ? (
                  <img
                    src={user.avatar}
                    alt={user.name}
                    className="w-8 h-8 rounded-full"
                  />
                ) : (
                  <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center">
                    <User className="w-4 h-4 text-white" />
                  </div>
                )}
                
                <button
                  onClick={handleLogout}
                  className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                  title="Logout"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar */}
        <Sidebar onWidgetDrag={() => {}} />

        {/* Dashboard Canvas */}
        <DashboardCanvas
          widgets={widgets}
          onAddWidget={addWidget}
          onRemoveWidget={removeWidget}
          onUpdateWidget={updateWidget}
        />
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