export interface WidgetConfig {
  id: string;
  type: 'chart' | 'kpi' | 'table';
  metric: string;
  title?: string;
  chartType?: 'bar' | 'line' | 'pie';
  position: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  filters?: Record<string, any>;
  startDate?: string;
  endDate?: string;
  refreshInterval?: number; // em segundos
  created_at?: string;
  updated_at?: string;
}

export interface DashboardConfig {
  id?: string;
  name: string;
  description?: string;
  widgets: WidgetConfig[];
  layout: {
    columns: number;
    rows: number;
  };
  settings: {
    autoRefresh?: boolean;
    refreshInterval?: number;
    theme?: 'light' | 'dark';
    isPublic?: boolean;
  };
  created_at?: string;
  updated_at?: string;
  created_by?: string;
  shared_with?: string[];
}

export interface SaveDashboardRequest {
  name: string;
  description?: string;
  config: DashboardConfig;
  is_public?: boolean;
  shared_with?: string[];
}

export interface SaveDashboardResponse {
  id: string;
  name: string;
  description?: string;
  config: DashboardConfig;
  share_token?: string;
  public_url?: string;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export interface SharedDashboard {
  id: string;
  name: string;
  description?: string;
  config: DashboardConfig;
  share_token: string;
  public_url: string;
  is_public: boolean;
  created_by: string;
  created_at: string;
}