export type UserRole = 'driver' | 'officer' | 'dispatcher' | 'admin';

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  phone?: string | null;
  district?: string | null;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Vehicle {
  id: number;
  driver_id: number | null;
  registration: string;
  vehicle_type: string;
  capacity_tons: number;
  status: 'idle' | 'active' | 'maintenance';
  created_at: string;
}

export interface RouteItem {
  id: number;
  name: string;
  source: string;
  destination: string;
  distance_km: number;
  estimated_minutes: number;
  road_type: string;
  waypoints: [number, number][];
  created_at: string;
}

export interface Delivery {
  id: number;
  vehicle_id: number | null;
  route_id: number | null;
  cargo_type: string;
  priority: 'low' | 'normal' | 'high' | 'emergency';
  origin_name: string;
  destination_name: string;
  origin_lat: number;
  origin_lng: number;
  dest_lat: number;
  dest_lng: number;
  status: 'pending' | 'in_transit' | 'delayed' | 'delivered' | 'cancelled';
  eta_minutes: number | null;
  notes?: string | null;
  created_at: string;
  updated_at: string;
}

export interface LiveVehicleLocation {
  vehicle_id: number;
  registration: string;
  vehicle_type: string;
  status: string;
  driver_id: number | null;
  latitude: number;
  longitude: number;
  speed_kmh: number;
  heading: number | null;
  recorded_at: string;
}

export interface Incident {
  id: number;
  reported_by: number | null;
  title: string;
  type: 'blocked' | 'landslide' | 'flooding' | 'bridge_damage' | 'accident' | 'other';
  severity: 'low' | 'moderate' | 'high' | 'critical';
  status: 'open' | 'verified' | 'resolved';
  latitude: number;
  longitude: number;
  location_name?: string | null;
  district?: string | null;
  description?: string | null;
  image_url?: string | null;
  created_at: string;
  updated_at: string;
}

export interface NotificationItem {
  id: number;
  user_id: number;
  title: string;
  message: string;
  severity: string;
  is_read: boolean;
  created_at: string;
}

export interface DashboardSummary {
  total_vehicles: number;
  active_vehicles: number;
  total_deliveries: number;
  in_transit_deliveries: number;
  delayed_deliveries: number;
  open_incidents: number;
  critical_incidents: number;
  unread_notifications: number;
}
