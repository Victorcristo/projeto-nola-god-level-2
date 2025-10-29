import axios from 'axios';
import { 
  ApiResponse, 
  TopProduct, 
  DeliveryTimeByRegion, 
  InactiveCustomer, 
  SalesTrendsResponse 
} from '@/types';

const API_BASE_URL = (import.meta as any).env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const analyticsApi = {
  // Top Products Analytics
  getTopProducts: async (params?: {
    start_date?: string;
    end_date?: string;
    channel?: string;
    store_id?: number;
    limit?: number;
  }): Promise<ApiResponse<TopProduct[]>> => {
    const response = await api.get('/analytics/top-products', { params });
    return response.data;
  },

  // Delivery Time Analytics
  getDeliveryTime: async (params?: {
    start_date?: string;
    end_date?: string;
    region_type?: 'city' | 'state';
    min_deliveries?: number;
  }): Promise<{ data: DeliveryTimeByRegion[]; analysis_period: string; total_deliveries_analyzed: number; overall_avg_delivery_days: number }> => {
    const response = await api.get('/analytics/delivery-time', { params });
    return response.data;
  },

  // Inactive Customers Analytics
  getInactiveCustomers: async (params?: {
    min_orders?: number;
    days_inactive?: number;
    min_total_spent?: number;
    limit?: number;
  }): Promise<{
    data: InactiveCustomer[];
    total_inactive_customers: number;
    analysis_criteria: Record<string, any>;
    segments_summary: Record<string, any>;
  }> => {
    const response = await api.get('/analytics/inactive-customers', { params });
    return response.data;
  },

  // Sales Trends Analytics
  getSalesTrends: async (params?: {
    current_start_date?: string;
    current_end_date?: string;
    compare_with_previous?: boolean;
    channel_filter?: string;
  }): Promise<SalesTrendsResponse> => {
    const response = await api.get('/analytics/sales-trends', { params });
    return response.data;
  },
};

export const healthApi = {
  checkHealth: async (): Promise<{ status: string; timestamp: string }> => {
    const response = await api.get('/health');
    return response.data;
  },

  checkDatabaseHealth: async (): Promise<{ status: string; connection_pool: string }> => {
    const response = await api.get('/health/database');
    return response.data;
  },
};

// Mock authentication API (for development)
export const authApi = {
  login: async (email: string, password: string): Promise<{ token: string; user: any }> => {
    // Mock login - in production, this would be a real API call
    await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate API delay
    
    if (email === 'admin@nola.com' && password === 'admin123') {
      const mockToken = 'mock-jwt-token-' + Date.now();
      const mockUser = {
        id: '1',
        name: 'Administrator',
        email: 'admin@nola.com',
        avatar: 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=32&h=32&fit=crop&crop=face'
      };
      
      localStorage.setItem('auth_token', mockToken);
      localStorage.setItem('user', JSON.stringify(mockUser));
      
      return { token: mockToken, user: mockUser };
    } else {
      throw new Error('Invalid credentials');
    }
  },

  logout: async (): Promise<void> => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
  },

  getCurrentUser: (): any | null => {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
  },

  isAuthenticated: (): boolean => {
    return !!localStorage.getItem('auth_token');
  },
};

export default api;