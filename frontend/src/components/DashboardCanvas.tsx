import React, { useState } from 'react';
import { Plus, Save, Download, Grid, Layout, Share2 } from 'lucide-react';
import Widget from './Widget';
import SaveDashboardModal from './SaveDashboardModal';
import { WidgetConfig, DashboardConfig } from '../types/dashboard';

interface DashboardCanvasProps {
  widgets: WidgetConfig[];
  onAddWidget: (widget: WidgetConfig) => void;
  onRemoveWidget: (id: string) => void;
  // onUpdateWidget removido pois não é utilizado
  currentDashboard?: DashboardConfig;
  onDashboardSaved?: (dashboardId: string) => void;
}

const DashboardCanvas: React.FC<DashboardCanvasProps> = ({
  widgets,
  onAddWidget,
  onRemoveWidget,
  // onUpdateWidget removido pois não é utilizado
  currentDashboard,
  onDashboardSaved
}) => {
  const [isDragOver, setIsDragOver] = useState(false);
  const [gridVisible, setGridVisible] = useState(true);
  const [showSaveModal, setShowSaveModal] = useState(false);
  const [showShareInfo, setShowShareInfo] = useState(false);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);

    try {
      const widgetData = JSON.parse(e.dataTransfer.getData('application/json'));
      const rect = e.currentTarget.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      const newWidget = {
        ...widgetData,
        id: `widget-${Date.now()}`,
        position: {
          x: Math.max(0, x - 150),
          y: Math.max(0, y - 100),
          width: 300,
          height: 200
        }
      };
      onAddWidget(newWidget);
    } catch (error) {
      console.error('Error parsing dropped widget data:', error);
    }
  };

  const saveLayout = () => {
    setShowSaveModal(true);
  };

  const exportToDashboard = () => {
    const config: DashboardConfig = {
      name: currentDashboard?.name || `Dashboard ${new Date().toLocaleDateString()}`,
      description: currentDashboard?.description || 'Dashboard criado no builder',
      widgets,
      layout: { columns: 12, rows: 8 },
      settings: {
        autoRefresh: true,
        refreshInterval: 300,
        theme: 'light',
        isPublic: false
      }
    };

    // Gerar JSON para download
    const dataStr = JSON.stringify(config, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `dashboard-config-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const shareCurrentDashboard = () => {
    if (currentDashboard?.id) {
      setShowShareInfo(true);
    } else {
      alert('Salve o dashboard primeiro para poder compartilhá-lo');
    }
  };

  const handleDashboardSaved = (dashboardId: string) => {
    setShowSaveModal(false);
    if (onDashboardSaved) {
      onDashboardSaved(dashboardId);
    }
  };

  return (
    <div className="flex-1 h-full bg-gray-50 relative overflow-auto">
      {/* Toolbar */}
      <div className="sticky top-0 z-10 bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-xl font-semibold text-gray-900">Dashboard Builder</h1>
            <div className="flex items-center space-x-2">
              <span className="text-sm text-gray-500">{widgets.length} widgets</span>
            </div>
          </div>
          
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setGridVisible(!gridVisible)}
              className={`btn-outline ${gridVisible ? 'bg-primary-50 border-primary-300' : ''}`}
              title="Toggle Grid"
            >
              <Grid className="w-4 h-4" />
            </button>
            
            <button
              onClick={saveLayout}
              className="btn-outline"
              title="Salvar Dashboard"
            >
              <Save className="w-4 h-4 mr-2" />
              {currentDashboard?.id ? 'Atualizar' : 'Salvar'}
            </button>
            
            <button
              onClick={shareCurrentDashboard}
              className="btn-outline"
              title="Compartilhar Dashboard"
              disabled={!currentDashboard?.id}
            >
              <Share2 className="w-4 h-4 mr-2" />
              Compartilhar
            </button>
            
            <button
              onClick={exportToDashboard}
              className="btn-outline"
              title="Exportar Configuração"
            >
              <Download className="w-4 h-4 mr-2" />
              Exportar JSON
            </button>
          </div>
        </div>
      </div>

      {/* Canvas */}
      <div
        className={`relative min-h-full p-6 ${isDragOver ? 'bg-primary-50' : ''} ${
          gridVisible ? 'bg-grid-pattern' : ''
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        style={{
          backgroundImage: gridVisible
            ? 'radial-gradient(circle, #e5e7eb 1px, transparent 1px)'
            : undefined,
          backgroundSize: gridVisible ? '20px 20px' : undefined,
        }}
      >
        {/* Drop Zone Indicator */}
        {isDragOver && (
          <div className="absolute inset-6 border-2 border-dashed border-primary-400 bg-primary-50/50 rounded-lg flex items-center justify-center z-20">
            <div className="text-center">
              <Plus className="w-12 h-12 text-primary-600 mx-auto mb-2" />
              <p className="text-primary-700 font-medium">Solte o widget aqui</p>
            </div>
          </div>
        )}

        {/* Empty State */}
        {widgets.length === 0 && !isDragOver && (
          <div className="absolute inset-6 flex items-center justify-center">
            <div className="text-center">
              <Layout className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Seu dashboard está vazio
              </h3>
              <p className="text-gray-500 mb-4 max-w-md">
                Arraste widgets da barra lateral para começar a construir seu dashboard personalizado.
              </p>
              <div className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md text-sm text-gray-700">
                <Plus className="w-4 h-4 mr-2" />
                Arraste widgets da barra lateral
              </div>
            </div>
          </div>
        )}

        {/* Widgets */}
        {widgets.map((widget) => (
          <div
            key={widget.id}
            className="absolute"
            style={{
              left: widget.position?.x || 0,
              top: widget.position?.y || 0,
              width: widget.position?.width || 300,
              height: widget.position?.height || 200,
            }}
          >
            <Widget
              id={widget.id}
              type={widget.type}
              config={{
                title: widget.title || '',
                dataSource: widget.metric || '',
                chartType: widget.chartType,
                format: 'number', // ou ajuste conforme necessário
              }}
              onRemove={onRemoveWidget}
              onEdit={(id) => {
                // In a real app, this would open a configuration modal
                console.log('Edit widget:', id);
              }}
            />
          </div>
        ))}
      </div>

      {/* Modal de Salvar Dashboard */}
      {showSaveModal && (
        <SaveDashboardModal
          isOpen={showSaveModal}
          onClose={() => setShowSaveModal(false)}
          widgets={widgets}
          dashboardConfig={currentDashboard}
          onSaved={handleDashboardSaved}
        />
      )}

      {/* Informações de Compartilhamento */}
      {showShareInfo && currentDashboard?.id && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-semibold">Compartilhar Dashboard</h3>
              <button
                onClick={() => setShowShareInfo(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                ✕
              </button>
            </div>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  ID do Dashboard
                </label>
                <div className="flex items-center space-x-2">
                  <input
                    type="text"
                    value={currentDashboard.id}
                    readOnly
                    className="flex-1 px-3 py-2 bg-gray-100 border border-gray-300 rounded-md text-sm"
                  />
                  <button
                    onClick={() => navigator.clipboard.writeText(currentDashboard.id || '')}
                    className="px-3 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 text-sm"
                  >
                    📋
                  </button>
                </div>
              </div>
              
              <div className="p-3 bg-blue-50 rounded-lg text-sm text-blue-700">
                <p><strong>💡 Como usar:</strong></p>
                <ul className="mt-1 space-y-1">
                  <li>• Use o modal "Salvar Dashboard" para gerar links de compartilhamento</li>
                  <li>• Configure se o dashboard é público ou privado</li>
                  <li>• Adicione emails para compartilhamento específico</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DashboardCanvas;