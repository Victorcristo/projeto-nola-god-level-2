import React, { useState } from 'react';
import { Plus, Save, Download, Upload, Grid, Layout } from 'lucide-react';
import Widget from './Widget';

interface DashboardCanvasProps {
  widgets: any[];
  onAddWidget: (widget: any) => void;
  onRemoveWidget: (id: string) => void;
  onUpdateWidget: (id: string, updates: any) => void;
}

const DashboardCanvas: React.FC<DashboardCanvasProps> = ({
  widgets,
  onAddWidget,
  onRemoveWidget,
  onUpdateWidget
}) => {
  const [isDragOver, setIsDragOver] = useState(false);
  const [gridVisible, setGridVisible] = useState(true);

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
        x: Math.max(0, x - 150), // Center widget on drop point
        y: Math.max(0, y - 100),
        width: 300,
        height: 200
      };

      onAddWidget(newWidget);
    } catch (error) {
      console.error('Error parsing dropped widget data:', error);
    }
  };

  const saveLayout = () => {
    const layout = {
      widgets,
      timestamp: new Date().toISOString(),
      version: '1.0'
    };
    localStorage.setItem('dashboard-layout', JSON.stringify(layout));
    alert('Layout salvo com sucesso!');
  };

  const loadLayout = () => {
    const saved = localStorage.getItem('dashboard-layout');
    if (saved) {
      try {
        const layout = JSON.parse(saved);
        // In a real app, you would dispatch this to your state management
        alert('Layout carregado! (Funcionalidade completa seria implementada com estado global)');
      } catch (error) {
        alert('Erro ao carregar layout salvo');
      }
    } else {
      alert('Nenhum layout salvo encontrado');
    }
  };

  const exportLayout = () => {
    const layout = {
      widgets,
      timestamp: new Date().toISOString(),
      version: '1.0'
    };
    const dataStr = JSON.stringify(layout, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `dashboard-layout-${new Date().toISOString().split('T')[0]}.json`;
    link.click();
    URL.revokeObjectURL(url);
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
              title="Save Layout"
            >
              <Save className="w-4 h-4 mr-2" />
              Salvar
            </button>
            
            <button
              onClick={loadLayout}
              className="btn-outline"
              title="Load Layout"
            >
              <Upload className="w-4 h-4 mr-2" />
              Carregar
            </button>
            
            <button
              onClick={exportLayout}
              className="btn-outline"
              title="Export Layout"
            >
              <Download className="w-4 h-4 mr-2" />
              Exportar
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
              left: widget.x || 0,
              top: widget.y || 0,
              width: widget.width || 300,
              height: widget.height || 200,
            }}
          >
            <Widget
              id={widget.id}
              type={widget.type}
              config={widget.config}
              onRemove={onRemoveWidget}
              onEdit={(id) => {
                // In a real app, this would open a configuration modal
                console.log('Edit widget:', id);
              }}
            />
          </div>
        ))}
      </div>
    </div>
  );
};

export default DashboardCanvas;