import type {
  DashboardSummary,
  Delivery,
  Incident,
  LiveVehicleLocation,
  NotificationItem,
  RouteItem,
  TokenResponse,
  User,
  Vehicle,
} from './types';

const TOKEN_KEY = 'raahi_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  if (options.body && !(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const res = await fetch(`/api/v1${path}`, { ...options, headers });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = (await res.json()) as { detail?: string };
      if (data.detail) message = data.detail;
    } catch {
      // ignore non-JSON error bodies
    }
    throw new Error(message);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  return (await res.json()) as T;
}

export const api = {
  login: (email: string, password: string) =>
    request<TokenResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  me: () => request<User>('/auth/me'),
  summary: () => request<DashboardSummary>('/dashboard/summary'),
  vehicles: () => request<Vehicle[]>('/vehicles'),
  createVehicle: (payload: {
    registration: string;
    vehicle_type: string;
    capacity_tons: number;
    status: string;
  }) =>
    request<Vehicle>('/vehicles', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  updateVehicleStatus: (id: number, status: Vehicle['status']) =>
    request<Vehicle>(`/vehicles/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),
  routes: () => request<RouteItem[]>('/routes'),
  deliveries: () => request<Delivery[]>('/deliveries'),
  updateDeliveryStatus: (id: number, status: Delivery['status']) =>
    request<Delivery>(`/deliveries/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),
  liveLocations: () => request<LiveVehicleLocation[]>('/gps/live'),
  incidents: () => request<Incident[]>('/incidents'),
  createIncident: (payload: {
    title: string;
    type: Incident['type'];
    severity: Incident['severity'];
    latitude: number;
    longitude: number;
    location_name?: string;
    district?: string;
    description?: string;
  }) =>
    request<Incident>('/incidents', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  updateIncidentStatus: (id: number, status: Incident['status']) =>
    request<Incident>(`/incidents/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),
  notifications: () => request<NotificationItem[]>('/notifications'),
  markNotificationRead: (id: number) =>
    request<NotificationItem>(`/notifications/${id}/read`, {
      method: 'PATCH',
    }),
};
