import { useState, useEffect } from 'react';
import { analyticsApi, healthApi, authApi } from '@/services/api';
import type { TopProduct, DeliveryTimeByRegion, InactiveCustomer, SalesTrendsResponse } from '@/types';

// Authentication hook
export const useAuth = () => {
  const [user, setUser] = useState(authApi.getCurrentUser());
  const [isLoading, setIsLoading] = useState(false);

  const login = async (email: string, password: string) => {
    setIsLoading(true);
    try {
      const result = await authApi.login(email, password);
      setUser(result.user);
      return result;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async () => {
    await authApi.logout();
    setUser(null);
  };

  return {
    user,
    isAuthenticated: authApi.isAuthenticated(),
    login,
    logout,
    isLoading,
  };
};

// Generic API hook
export const useApi = <T>(
  apiCall: () => Promise<T>,
  dependencies: any[] = []
) => {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await apiCall();
      setData(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, dependencies);

  return { data, loading, error, refetch: fetchData };
};

// Analytics hooks
export const useTopProducts = (params?: Parameters<typeof analyticsApi.getTopProducts>[0]) => {
  return useApi(
    () => analyticsApi.getTopProducts(params),
    [JSON.stringify(params)]
  );
};

export const useDeliveryTime = (params?: Parameters<typeof analyticsApi.getDeliveryTime>[0]) => {
  return useApi(
    () => analyticsApi.getDeliveryTime(params),
    [JSON.stringify(params)]
  );
};

export const useInactiveCustomers = (params?: Parameters<typeof analyticsApi.getInactiveCustomers>[0]) => {
  return useApi(
    () => analyticsApi.getInactiveCustomers(params),
    [JSON.stringify(params)]
  );
};

export const useSalesTrends = (params?: Parameters<typeof analyticsApi.getSalesTrends>[0]) => {
  return useApi(
    () => analyticsApi.getSalesTrends(params),
    [JSON.stringify(params)]
  );
};

export const useHealthCheck = () => {
  return useApi(() => healthApi.checkHealth(), []);
};

// Dashboard state hook
export const useDashboard = () => {
  const [widgets, setWidgets] = useState<any[]>([]);
  const [selectedWidget, setSelectedWidget] = useState<string | null>(null);

  const addWidget = (widget: any) => {
    setWidgets(prev => [...prev, { ...widget, id: Date.now().toString() }]);
  };

  const removeWidget = (id: string) => {
    setWidgets(prev => prev.filter(w => w.id !== id));
  };

  const updateWidget = (id: string, updates: any) => {
    setWidgets(prev => prev.map(w => w.id === id ? { ...w, ...updates } : w));
  };

  const moveWidget = (id: string, x: number, y: number) => {
    updateWidget(id, { x, y });
  };

  return {
    widgets,
    selectedWidget,
    setSelectedWidget,
    addWidget,
    removeWidget,
    updateWidget,
    moveWidget,
  };
};

// Local storage hook
export const useLocalStorage = <T>(key: string, initialValue: T) => {
  const [storedValue, setStoredValue] = useState<T>(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      return initialValue;
    }
  });

  const setValue = (value: T | ((val: T) => T)) => {
    try {
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.error('Error saving to localStorage:', error);
    }
  };

  return [storedValue, setValue] as const;
};