import api from './api';
import { 
  DashboardConfig, 
  SaveDashboardRequest, 
  SaveDashboardResponse, 
  SharedDashboard 
} from '../types/dashboard';

class DashboardService {
  // Salvar dashboard
  async saveDashboard(dashboardData: SaveDashboardRequest): Promise<SaveDashboardResponse> {
    try {
      const response = await api.post('/dashboards', dashboardData);
      return response.data;
    } catch (error) {
      console.error('Erro ao salvar dashboard:', error);
      throw new Error('Falha ao salvar dashboard');
    }
  }

  // Atualizar dashboard existente
  async updateDashboard(id: string, dashboardData: Partial<SaveDashboardRequest>): Promise<SaveDashboardResponse> {
    try {
      const response = await api.put(`/dashboards/${id}`, dashboardData);
      return response.data;
    } catch (error) {
      console.error('Erro ao atualizar dashboard:', error);
      throw new Error('Falha ao atualizar dashboard');
    }
  }

  // Listar dashboards do usuário
  async getDashboards(): Promise<SaveDashboardResponse[]> {
    try {
      const response = await api.get('/dashboards');
      return response.data;
    } catch (error) {
      console.error('Erro ao carregar dashboards:', error);
      throw new Error('Falha ao carregar dashboards');
    }
  }

  // Obter dashboard por ID
  async getDashboard(id: string): Promise<SaveDashboardResponse> {
    try {
      const response = await api.get(`/dashboards/${id}`);
      return response.data;
    } catch (error) {
      console.error('Erro ao carregar dashboard:', error);
      throw new Error('Dashboard não encontrado');
    }
  }

  // Obter dashboard compartilhado por token
  async getSharedDashboard(token: string): Promise<SharedDashboard> {
    try {
      const response = await api.get(`/dashboards/shared/${token}`);
      return response.data;
    } catch (error) {
      console.error('Erro ao carregar dashboard compartilhado:', error);
      throw new Error('Dashboard compartilhado não encontrado');
    }
  }

  // Deletar dashboard
  async deleteDashboard(id: string): Promise<void> {
    try {
      await api.delete(`/dashboards/${id}`);
    } catch (error) {
      console.error('Erro ao deletar dashboard:', error);
      throw new Error('Falha ao deletar dashboard');
    }
  }

  // Compartilhar dashboard
  async shareDashboard(id: string, options: { 
    isPublic?: boolean; 
    sharedWith?: string[]; 
    expiresAt?: string;
  }): Promise<{ shareToken: string; publicUrl: string }> {
    try {
      const response = await api.post(`/dashboards/${id}/share`, options);
      return response.data;
    } catch (error) {
      console.error('Erro ao compartilhar dashboard:', error);
      throw new Error('Falha ao compartilhar dashboard');
    }
  }

  // Gerar link de exportação
  generateExportUrl(dashboardId: string, format: 'json' | 'pdf' | 'png' = 'json'): string {
    return `${api.defaults.baseURL}/dashboards/${dashboardId}/export?format=${format}`;
  }

  // Exportar dashboard como JSON
  async exportDashboard(id: string): Promise<DashboardConfig> {
    try {
      const response = await api.get(`/dashboards/${id}/export`);
      return response.data;
    } catch (error) {
      console.error('Erro ao exportar dashboard:', error);
      throw new Error('Falha ao exportar dashboard');
    }
  }

  // Importar dashboard de JSON
  async importDashboard(configJson: string, name?: string): Promise<SaveDashboardResponse> {
    try {
      const config = JSON.parse(configJson);
      const dashboardData: SaveDashboardRequest = {
        name: name || `Dashboard Importado ${new Date().toLocaleDateString()}`,
        description: 'Dashboard importado de arquivo JSON',
        config: config,
        is_public: false
      };
      return await this.saveDashboard(dashboardData);
    } catch (error) {
      console.error('Erro ao importar dashboard:', error);
      throw new Error('Arquivo JSON inválido ou falha na importação');
    }
  }

  // Duplicar dashboard
  async duplicateDashboard(id: string, newName?: string): Promise<SaveDashboardResponse> {
    try {
      const dashboard = await this.getDashboard(id);
      const duplicatedData: SaveDashboardRequest = {
        name: newName || `${dashboard.name} (Cópia)`,
        description: dashboard.description,
        config: {
          ...dashboard.config,
          widgets: dashboard.config.widgets.map(widget => ({
            ...widget,
            id: `${widget.id}_copy_${Date.now()}`
          }))
        },
        is_public: false
      };
      return await this.saveDashboard(duplicatedData);
    } catch (error) {
      console.error('Erro ao duplicar dashboard:', error);
      throw new Error('Falha ao duplicar dashboard');
    }
  }

  // Validar configuração do dashboard
  validateDashboardConfig(config: DashboardConfig): { isValid: boolean; errors: string[] } {
    const errors: string[] = [];

    if (!config.name || config.name.trim().length === 0) {
      errors.push('Nome do dashboard é obrigatório');
    }

    if (!config.widgets || !Array.isArray(config.widgets)) {
      errors.push('Dashboard deve conter ao menos um widget');
    }

    if (config.widgets.length === 0) {
      errors.push('Dashboard não pode estar vazio');
    }

    // Validar widgets
    config.widgets.forEach((widget, index) => {
      if (!widget.id || widget.id.trim().length === 0) {
        errors.push(`Widget ${index + 1}: ID é obrigatório`);
      }

      if (!widget.type || !['chart', 'kpi', 'table'].includes(widget.type)) {
        errors.push(`Widget ${index + 1}: Tipo inválido`);
      }

      if (!widget.metric || widget.metric.trim().length === 0) {
        errors.push(`Widget ${index + 1}: Métrica é obrigatória`);
      }

      if (!widget.position) {
        errors.push(`Widget ${index + 1}: Posição é obrigatória`);
      }
    });

    // Verificar IDs únicos
    const widgetIds = config.widgets.map(w => w.id);
    const uniqueIds = new Set(widgetIds);
    if (uniqueIds.size !== widgetIds.length) {
      errors.push('IDs dos widgets devem ser únicos');
    }

    return {
      isValid: errors.length === 0,
      errors
    };
  }
}

export const dashboardService = new DashboardService();