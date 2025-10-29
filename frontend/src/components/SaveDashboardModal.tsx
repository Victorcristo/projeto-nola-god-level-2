import React, { useState, useRef } from 'react';
import { useDashboard } from '../hooks/useDashboard';
import { DashboardConfig, WidgetConfig } from '../types/dashboard';

interface SaveDashboardModalProps {
  isOpen: boolean;
  onClose: () => void;
  widgets: WidgetConfig[];
  dashboardConfig?: DashboardConfig;
  onSaved?: (dashboardId: string) => void;
}

const SaveDashboardModal: React.FC<SaveDashboardModalProps> = ({
  isOpen,
  onClose,
  widgets,
  dashboardConfig,
  onSaved
}) => {
  const [name, setName] = useState(dashboardConfig?.name || '');
  const [description, setDescription] = useState(dashboardConfig?.description || '');
  const [isPublic, setIsPublic] = useState(dashboardConfig?.settings?.isPublic || false);
  const [sharedEmails, setSharedEmails] = useState('');
  const [shareToken, setShareToken] = useState<string | null>(null);
  const [shareUrl, setShareUrl] = useState<string | null>(null);
  const [showShareOptions, setShowShareOptions] = useState(false);
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const {
    loading,
    error,
    saveDashboard,
    updateDashboard,
    shareDashboard,
    exportDashboard,
    importDashboard,
    validateConfig,
    generateShareUrl,
    clearError
  } = useDashboard();

  const isEditing = !!dashboardConfig?.id;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    clearError();

    if (!name.trim()) {
      return;
    }

    try {
      const config: DashboardConfig = {
        name: name.trim(),
        description: description.trim(),
        widgets,
        layout: { columns: 12, rows: 8 },
        settings: {
          autoRefresh: true,
          refreshInterval: 300,
          theme: 'light',
          isPublic
        }
      };

      // Validar configuração
      const validation = validateConfig(config);
      if (!validation.isValid) {
        console.error('Configuração inválida:', validation.errors);
        return;
      }

      let savedDashboard;
      if (isEditing && dashboardConfig.id) {
        savedDashboard = await updateDashboard(dashboardConfig.id, {
          name: name.trim(),
          description: description.trim(),
          config,
          is_public: isPublic,
          shared_with: sharedEmails ? sharedEmails.split(',').map(email => email.trim()) : []
        });
      } else {
        savedDashboard = await saveDashboard({
          name: name.trim(),
          description: description.trim(),
          config,
          is_public: isPublic,
          shared_with: sharedEmails ? sharedEmails.split(',').map(email => email.trim()) : []
        });
      }

      if (onSaved) {
        onSaved(savedDashboard.id);
      }
      
      onClose();
    } catch (err) {
      console.error('Erro ao salvar dashboard:', err);
    }
  };

  const handleShare = async () => {
    if (!dashboardConfig?.id) return;

    try {
      const shareData = await shareDashboard(dashboardConfig.id, {
        isPublic,
        sharedWith: sharedEmails ? sharedEmails.split(',').map(email => email.trim()) : []
      });
      
      setShareToken(shareData.shareToken);
      setShareUrl(generateShareUrl(shareData.shareToken));
      setShowShareOptions(true);
    } catch (err) {
      console.error('Erro ao compartilhar dashboard:', err);
    }
  };

  const handleExport = async () => {
    if (!dashboardConfig?.id) return;

    try {
      await exportDashboard(dashboardConfig.id);
    } catch (err) {
      console.error('Erro ao exportar dashboard:', err);
    }
  };

  const handleImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    try {
      const imported = await importDashboard(file, `${file.name.replace('.json', '')} Importado`);
      if (onSaved) {
        onSaved(imported.id);
      }
      onClose();
    } catch (err) {
      console.error('Erro ao importar dashboard:', err);
    }
  };

  const copyToClipboard = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      // Mostrar feedback de copiado
    } catch (err) {
      console.error('Erro ao copiar:', err);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md max-h-screen overflow-y-auto">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold">
            {isEditing ? 'Editar Dashboard' : 'Salvar Dashboard'}
          </h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            ✕
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Nome do Dashboard *
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Ex: Dashboard de Vendas"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Descrição
            </label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={3}
              placeholder="Descreva o propósito deste dashboard..."
            />
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              id="isPublic"
              checked={isPublic}
              onChange={(e) => setIsPublic(e.target.checked)}
              className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            />
            <label htmlFor="isPublic" className="ml-2 block text-sm text-gray-900">
              Dashboard público (visível para todos)
            </label>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Compartilhar com (emails separados por vírgula)
            </label>
            <input
              type="text"
              value={sharedEmails}
              onChange={(e) => setSharedEmails(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="usuario1@email.com, usuario2@email.com"
            />
          </div>

          <div className="flex flex-col space-y-2">
            <button
              type="submit"
              disabled={loading || !name.trim()}
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? 'Salvando...' : (isEditing ? 'Atualizar' : 'Salvar Dashboard')}
            </button>

            {isEditing && (
              <>
                <button
                  type="button"
                  onClick={handleShare}
                  disabled={loading}
                  className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 disabled:opacity-50"
                >
                  🔗 Gerar Link de Compartilhamento
                </button>

                <button
                  type="button"
                  onClick={handleExport}
                  disabled={loading}
                  className="w-full bg-purple-600 text-white py-2 px-4 rounded-md hover:bg-purple-700 disabled:opacity-50"
                >
                  📥 Exportar Dashboard
                </button>
              </>
            )}

            <div className="border-t pt-2">
              <input
                ref={fileInputRef}
                type="file"
                accept=".json"
                onChange={handleImport}
                className="hidden"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={loading}
                className="w-full bg-gray-600 text-white py-2 px-4 rounded-md hover:bg-gray-700 disabled:opacity-50"
              >
                📤 Importar Dashboard
              </button>
            </div>
          </div>
        </form>

        {/* Modal de compartilhamento */}
        {showShareOptions && shareUrl && (
          <div className="mt-6 p-4 bg-gray-50 rounded-lg">
            <h3 className="font-medium text-gray-900 mb-2">Link de Compartilhamento</h3>
            <div className="flex items-center space-x-2">
              <input
                type="text"
                value={shareUrl}
                readOnly
                className="flex-1 px-3 py-2 bg-white border border-gray-300 rounded-md text-sm"
              />
              <button
                onClick={() => copyToClipboard(shareUrl)}
                className="px-3 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 text-sm"
              >
                📋 Copiar
              </button>
            </div>
            <p className="text-xs text-gray-600 mt-2">
              Compartilhe este link para dar acesso ao dashboard
            </p>
          </div>
        )}

        {/* Informações do dashboard */}
        <div className="mt-4 p-3 bg-blue-50 rounded-lg">
          <h4 className="font-medium text-blue-900 mb-2">📊 Resumo do Dashboard</h4>
          <div className="text-sm text-blue-700 space-y-1">
            <p>• {widgets.length} widget(s) configurado(s)</p>
            <p>• Última atualização: {new Date().toLocaleString('pt-BR')}</p>
            {isEditing && dashboardConfig.created_at && (
              <p>• Criado em: {new Date(dashboardConfig.created_at).toLocaleString('pt-BR')}</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SaveDashboardModal;