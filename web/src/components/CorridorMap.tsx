import { useEffect, useRef } from 'react';
import L from 'leaflet';
import type { Incident, LiveVehicleLocation, RouteItem } from '../types';

interface CorridorMapProps {
  routes: RouteItem[];
  vehicles: LiveVehicleLocation[];
  incidents: Incident[];
  heightClass?: string;
}

const SEVERITY_COLORS: Record<string, string> = {
  critical: '#ef4444',
  high: '#f97316',
  moderate: '#f59e0b',
  low: '#38bdf8',
};

export function CorridorMap({
  routes,
  vehicles,
  incidents,
  heightClass = 'h-[460px]',
}: CorridorMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerGroupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [30.22, 78.52],
      zoom: 10,
      zoomControl: true,
    });

    const mapboxToken = import.meta.env.VITE_MAPBOX_TOKEN as string | undefined;
    const isPublicMapboxToken = Boolean(mapboxToken && mapboxToken.startsWith('pk.'));

    if (isPublicMapboxToken) {
      L.tileLayer(
        `https://api.mapbox.com/styles/v1/mapbox/dark-v11/tiles/{z}/{x}/{y}?access_token=${mapboxToken}`,
        {
          attribution: '&copy; Mapbox &copy; OpenStreetMap',
          tileSize: 512,
          zoomOffset: -1,
          maxZoom: 18,
        }
      ).addTo(map);
    } else {
      L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap &copy; CARTO',
        subdomains: 'abcd',
        maxZoom: 18,
      }).addTo(map);
    }

    layerGroupRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layerGroupRef.current = null;
    };
  }, []);

  useEffect(() => {
    const group = layerGroupRef.current;
    if (!group) return;
    group.clearLayers();

    // Draw corridors / routes
    routes.forEach((route, idx) => {
      if (!route.waypoints?.length) return;
      const isAlt = route.road_type === 'state_highway';
      L.polyline(route.waypoints, {
        color: isAlt ? '#10b981' : '#38bdf8',
        weight: 4,
        opacity: 0.85,
        dashArray: isAlt ? '8 8' : undefined,
      })
        .bindPopup(
          `<div style="min-width:190px">
            <div style="font-weight:700;margin-bottom:4px">${route.name}</div>
            <div style="font-size:12px;color:#cbd5e1">
              Distance: ${route.distance_km} km<br/>
              Est. Time: ${Math.round(route.estimated_minutes)} min<br/>
              Type: ${idx === 1 ? 'Alternate Hill Route' : route.road_type.replace('_', ' ')}
            </div>
          </div>`
        )
        .addTo(group);
    });

    // Draw incident pins
    incidents.forEach((inc) => {
      if (inc.status === 'resolved') return;
      const color = SEVERITY_COLORS[inc.severity] ?? '#f59e0b';
      const icon = L.divIcon({
        className: '',
        html: `<div style="width:18px;height:18px;border-radius:9999px;background:${color};border:2px solid #fff;box-shadow:0 0 14px ${color};"></div>`,
        iconSize: [18, 18],
        iconAnchor: [9, 9],
      });

      L.marker([inc.latitude, inc.longitude], { icon })
        .bindPopup(
          `<div style="min-width:210px">
            <div style="font-size:11px;font-weight:700;color:${color};text-transform:uppercase">${inc.severity} · ${inc.type.replace('_', ' ')}</div>
            <div style="font-weight:600;margin:2px 0 4px">${inc.title}</div>
            <div style="font-size:12px;color:#cbd5e1">${inc.location_name ?? ''}</div>
            ${inc.description ? `<div style="font-size:12px;color:#94a3b8;margin-top:4px">${inc.description}</div>` : ''}
          </div>`
        )
        .addTo(group);
    });

    // Draw live vehicle markers
    vehicles.forEach((v) => {
      const icon = L.divIcon({
        className: '',
        html: `<div style="display:flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:8px;background:#0ea5e9;border:2px solid #e0f2fe;color:#fff;font-size:11px;font-weight:800;box-shadow:0 0 14px rgba(14,165,233,0.7);">🚚</div>`,
        iconSize: [28, 28],
        iconAnchor: [14, 14],
      });

      L.marker([v.latitude, v.longitude], { icon })
        .bindPopup(
          `<div style="min-width:180px">
            <div style="font-weight:700">${v.registration}</div>
            <div style="font-size:12px;color:#cbd5e1">
              Type: ${v.vehicle_type.replace('_', ' ')}<br/>
              Speed: ${v.speed_kmh.toFixed(1)} km/h<br/>
              Status: ${v.status.toUpperCase()}
            </div>
          </div>`
        )
        .addTo(group);
    });
  }, [routes, vehicles, incidents]);

  return (
    <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-slate-900">
      <div ref={containerRef} className={`${heightClass} w-full`} />
      <div className="pointer-events-none absolute bottom-3 left-3 z-[400] flex flex-wrap gap-2 rounded-xl border border-slate-700/80 bg-slate-950/85 px-3 py-2 text-[11px] text-slate-300 backdrop-blur">
        <span className="flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-sky-400" /> NH-07 Primary
        </span>
        <span className="flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-400" /> Alternate Route
        </span>
        <span className="flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-red-500" /> Critical Incident
        </span>
        <span className="flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-orange-500" /> High Incident
        </span>
      </div>
    </div>
  );
}
