import { useState, useCallback } from 'react';
import { dashboardService } from '../services/dashboardService';
import { 
  DashboardConfig, 
  SaveDashboardRequest, 
  SaveDashboardResponse 
} from '../types/dashboard';

export const useDashboard = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dashboards, setDashboards] = useState<SaveDashboardResponse[]>([]);
  const [currentDashboard, setCurrentDashboard] = useState<SaveDashboardResponse | null>(null);

  // Salvar dashboard
  const saveDashboard = useCallback(async (dashboardData: SaveDashboardRequest) => {
    setLoading(true);
    setError(null);
    try {
      const savedDashboard = await dashboardService.saveDashboard(dashboardData);
      setCurrentDashboard(savedDashboard);
      
      // Atualizar lista de dashboards
      setDashboards(prev => [...prev, savedDashboard]);
      
      return savedDashboard;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao salvar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Atualizar dashboard
  const updateDashboard = useCallback(async (id: string, dashboardData: Partial<SaveDashboardRequest>) => {
    setLoading(true);
    setError(null);
    try {
      const updatedDashboard = await dashboardService.updateDashboard(id, dashboardData);
      setCurrentDashboard(updatedDashboard);
      
      // Atualizar na lista
      setDashboards(prev => 
        prev.map(d => d.id === id ? updatedDashboard : d)
      );
      
      return updatedDashboard;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao atualizar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Carregar dashboards
  const loadDashboards = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const loadedDashboards = await dashboardService.getDashboards();
      setDashboards(loadedDashboards);
      return loadedDashboards;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao carregar dashboards';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Carregar dashboard específico
  const loadDashboard = useCallback(async (id: string) => {
    setLoading(true);
    setError(null);
    try {
      const dashboard = await dashboardService.getDashboard(id);
      setCurrentDashboard(dashboard);
      return dashboard;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao carregar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Deletar dashboard
  const deleteDashboard = useCallback(async (id: string) => {
    setLoading(true);
    setError(null);
    try {
      await dashboardService.deleteDashboard(id);
      
      // Remover da lista
      setDashboards(prev => prev.filter(d => d.id !== id));
      
      // Limpar se for o dashboard atual
      if (currentDashboard?.id === id) {
        setCurrentDashboard(null);
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao deletar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [currentDashboard]);

  // Compartilhar dashboard
  const shareDashboard = useCallback(async (
    id: string, 
    options: { isPublic?: boolean; sharedWith?: string[]; expiresAt?: string }
  ) => {
    setLoading(true);
    setError(null);
    try {
      const shareData = await dashboardService.shareDashboard(id, options);
      return shareData;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao compartilhar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Exportar dashboard
  const exportDashboard = useCallback(async (id: string) => {
    setLoading(true);
    setError(null);
    try {
      const config = await dashboardService.exportDashboard(id);
      
      // Criar arquivo para download
      const dataStr = JSON.stringify(config, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      const url = URL.createObjectURL(dataBlob);
      
      // Trigger download
      const link = document.createElement('a');
      link.href = url;
      link.download = `dashboard-${id}-${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
      
      return config;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao exportar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Importar dashboard
  const importDashboard = useCallback(async (file: File, name?: string) => {
    setLoading(true);
    setError(null);
    try {
      const text = await file.text();
      const imported = await dashboardService.importDashboard(text, name);
      
      // Adicionar à lista
      setDashboards(prev => [...prev, imported]);
      setCurrentDashboard(imported);
      
      return imported;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao importar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Duplicar dashboard
  const duplicateDashboard = useCallback(async (id: string, newName?: string) => {
    setLoading(true);
    setError(null);
    try {
      const duplicated = await dashboardService.duplicateDashboard(id, newName);
      
      // Adicionar à lista
      setDashboards(prev => [...prev, duplicated]);
      
      return duplicated;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao duplicar dashboard';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Validar configuração
  const validateConfig = useCallback((config: DashboardConfig) => {
    return dashboardService.validateDashboardConfig(config);
  }, []);

  // Gerar URL de compartilhamento
  const generateShareUrl = useCallback((shareToken: string) => {
    return `${window.location.origin}/shared/${shareToken}`;
  }, []);

  // Limpar erro
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    // Estado
    loading,
    error,
    dashboards,
    currentDashboard,
    
    // Ações
    saveDashboard,
    updateDashboard,
    loadDashboards,
    loadDashboard,
    deleteDashboard,
    shareDashboard,
    exportDashboard,
    importDashboard,
    duplicateDashboard,
    validateConfig,
    generateShareUrl,
    clearError,
    
    // Setters
    setCurrentDashboard
  };
};