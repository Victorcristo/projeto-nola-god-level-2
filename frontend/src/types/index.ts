// Types for the dashboard application

export interface User {
  id: string;
  name: string;
  email: string;
  avatar?: string;
}

export interface DashboardItem {
  id: string;
  type: WidgetType;
  x: number;
  y: number;
  width: number;
  height: number;
  config: WidgetConfig;
}

export type WidgetType = 'chart' | 'table' | 'kpi' | 'metric';

export interface WidgetConfig {
  title: string;
  dataSource: string;
  chartType?: ChartType;
  filters?: Record<string, any>;
  refreshInterval?: number;
}

export type ChartType = 'line' | 'bar' | 'pie' | 'area' | 'scatter';

export interface MetricData {
  label: string;
  value: number | string;
  change?: number;
  changeType?: 'increase' | 'decrease';
  format?: 'number' | 'currency' | 'percentage';
}

export interface ChartData {
  labels: string[];
  datasets: {
    label: string;
    data: number[];
    backgroundColor?: string | string[];
    borderColor?: string;
    fill?: boolean;
  }[];
}

export interface TableData {
  headers: string[];
  rows: (string | number)[][];
}

export interface ApiResponse<T> {
  data: T;
  total?: number;
  skip?: number;
  limit?: number;
}

// Analytics API types
export interface TopProduct {
  product_id: number;
  product_code: string;
  product_name: string;
  category?: string;
  brand?: string;
  total_orders: number;
  total_quantity: number;
  total_revenue: number;
  avg_price: number;
  avg_order_quantity: number;
}

export interface DeliveryTimeByRegion {
  region: string;
  total_deliveries: number;
  avg_delivery_days: number;
  min_delivery_days: number;
  max_delivery_days: number;
  median_delivery_days: number;
}

export interface InactiveCustomer {
  customer_id: number;
  customer_code: string;
  customer_name: string;
  email?: string;
  phone?: string;
  city?: string;
  state?: string;
  total_orders: number;
  total_spent: number;
  avg_order_value: number;
  last_purchase_date: string;
  days_since_last_purchase: number;
  customer_segment: string;
}

export interface DailySalesTrend {
  date: string;
  channel_code: string;
  channel_name: string;
  daily_revenue: number;
  daily_orders: number;
  avg_ticket_size: number;
}

export interface SalesTrendsResponse {
  current_period_trends: DailySalesTrend[];
  previous_period_trends: DailySalesTrend[];
  period_comparison: {
    current_period: Record<string, any>;
    previous_period: Record<string, any>;
    growth_metrics: Record<string, any>;
  };
  analysis_info: Record<string, any>;
}

// Drag and drop types
export interface DragItem {
  id: string;
  type: WidgetType;
  config?: Partial<WidgetConfig>;
}

export interface DropResult {
  x: number;
  y: number;
  item: DragItem;
}