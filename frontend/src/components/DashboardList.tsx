import React, { useEffect } from 'react';
import { useDashboard } from '../hooks/useDashboard';

interface DashboardListProps {
  onSelectDashboard?: (dashboardId: string) => void;
  onEditDashboard?: (dashboardId: string) => void;
  className?: string;
}

const DashboardList: React.FC<DashboardListProps> = ({
  onSelectDashboard,
  onEditDashboard,
  className = ''
}) => {
  const {
    loading,
    error,
    dashboards,
    loadDashboards,
    deleteDashboard,
    duplicateDashboard,
    clearError
  } = useDashboard();

  useEffect(() => {
    loadDashboards();
  }, [loadDashboards]);

  const handleDelete = async (id: string, name: string) => {
    if (window.confirm(`Tem certeza que deseja excluir o dashboard "${name}"?`)) {
      try {
        await deleteDashboard(id);
      } catch (err) {
        console.error('Erro ao deletar dashboard:', err);
      }
    }
  };

  const handleDuplicate = async (id: string, name: string) => {
    try {
      await duplicateDashboard(id, `${name} (Cópia)`);
    } catch (err) {
      console.error('Erro ao duplicar dashboard:', err);
    }
  };

  if (loading) {
    return (
      <div className={`p-4 ${className}`}>
        <div className="flex items-center justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span className="ml-2">Carregando dashboards...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`p-4 ${className}`}>
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          <div className="flex justify-between items-center">
            <span>{error}</span>
            <button
              onClick={clearError}
              className="text-red-500 hover:text-red-700"
            >
              ✕
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (dashboards.length === 0) {
    return (
      <div className={`p-4 text-center ${className}`}>
        <div className="text-gray-500">
          <div className="text-4xl mb-2">📊</div>
          <h3 className="text-lg font-medium">Nenhum dashboard salvo</h3>
          <p className="text-sm">Crie seu primeiro dashboard para começar!</p>
        </div>
      </div>
    );
  }

  return (
    <div className={`p-4 ${className}`}>
      <h3 className="text-lg font-semibold mb-4">Meus Dashboards ({dashboards.length})</h3>
      
      <div className="space-y-3">
        {dashboards.map((dashboard) => (
          <div
            key={dashboard.id}
            className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <h4 className="font-medium text-gray-900">{dashboard.name}</h4>
                {dashboard.description && (
                  <p className="text-sm text-gray-600 mt-1">{dashboard.description}</p>
                )}
                <div className="flex items-center space-x-4 mt-2 text-xs text-gray-500">
                  <span>
                    📊 {dashboard.config.widgets.length} widget(s)
                  </span>
                  <span>
                    📅 {new Date(dashboard.created_at).toLocaleDateString('pt-BR')}
                  </span>
                  {dashboard.config.settings.isPublic && (
                    <span className="bg-green-100 text-green-800 px-2 py-1 rounded">
                      🌐 Público
                    </span>
                  )}
                </div>
              </div>

              <div className="flex items-center space-x-2 ml-4">
                {onSelectDashboard && (
                  <button
                    onClick={() => onSelectDashboard(dashboard.id)}
                    className="px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700"
                    title="Abrir dashboard"
                  >
                    📂 Abrir
                  </button>
                )}
                
                {onEditDashboard && (
                  <button
                    onClick={() => onEditDashboard(dashboard.id)}
                    className="px-3 py-1 bg-gray-600 text-white text-sm rounded hover:bg-gray-700"
                    title="Editar dashboard"
                  >
                    ✏️ Editar
                  </button>
                )}

                <button
                  onClick={() => handleDuplicate(dashboard.id, dashboard.name)}
                  className="px-3 py-1 bg-purple-600 text-white text-sm rounded hover:bg-purple-700"
                  title="Duplicar dashboard"
                >
                  📋 Copiar
                </button>

                <button
                  onClick={() => handleDelete(dashboard.id, dashboard.name)}
                  className="px-3 py-1 bg-red-600 text-white text-sm rounded hover:bg-red-700"
                  title="Excluir dashboard"
                >
                  🗑️ Excluir
                </button>
              </div>
            </div>

            {/* Estatísticas do dashboard */}
            <div className="mt-3 p-2 bg-gray-50 rounded text-xs">
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <span className="font-medium">Widgets:</span>
                  {dashboard.config.widgets.map(widget => widget.type).join(', ')}
                </div>
                <div>
                  <span className="font-medium">Última atualização:</span> {' '}
                  {new Date(dashboard.updated_at).toLocaleDateString('pt-BR')}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 p-3 bg-blue-50 rounded-lg text-sm text-blue-700">
        <h4 className="font-medium mb-1">💡 Dicas:</h4>
        <ul className="space-y-1 text-xs">
          <li>• Use "Copiar" para criar variações de dashboards existentes</li>
          <li>• Dashboards públicos podem ser acessados por qualquer pessoa</li>
          <li>• Exporte seus dashboards para backup ou compartilhamento</li>
        </ul>
      </div>
    </div>
  );
};

export default DashboardList;