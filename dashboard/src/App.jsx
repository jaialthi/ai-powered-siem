import React, { useState, useEffect } from 'react';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Shield, Activity, AlertTriangle, TrendingUp, Eye, Zap } from 'lucide-react';

export default function App() {
  const [stats, setStats] = useState({ total_alerts: 0, ml_trained: false });
  const [alerts, setAlerts] = useState([]);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const statsRes = await fetch('http://localhost:8001/stats');
        const statsData = await statsRes.json();
        setStats(statsData);

        const alertsRes = await fetch('http://localhost:8001/alerts?limit=10');
        const alertsData = await alertsRes.json();
        setAlerts(alertsData.alerts || []);

        const logsRes = await fetch('http://localhost:9200/logs/_search?size=20&sort=timestamp:desc');
        const logsData = await logsRes.json();
        setLogs(logsData.hits?.hits || []);
        
        setLoading(false);
      } catch (error) {
        console.error('Error fetching data:', error);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  const severityData = logs.reduce((acc, log) => {
    const severity = log._source.severity || 'unknown';
    acc[severity] = (acc[severity] || 0) + 1;
    return acc;
  }, {});

  const pieData = Object.entries(severityData).map(([name, value]) => ({ name, value }));

  const sourceData = logs.reduce((acc, log) => {
    const source = log._source.source || 'unknown';
    acc[source] = (acc[source] || 0) + 1;
    return acc;
  }, {});

  const barData = Object.entries(sourceData).map(([source, count]) => ({ source, count }));

  const COLORS = {
    critical: '#ef4444',
    warning: '#f59e0b',
    info: '#3b82f6'
  };

  const recentAlerts = alerts.slice(0, 5);
  const recentLogs = logs.slice(0, 8);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-blue-400 text-xl">Loading SIEM Dashboard...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 p-6">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Shield className="w-10 h-10 text-blue-400" />
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            AI-Powered SIEM
          </h1>
        </div>
        <p className="text-gray-400">Real-time Security Monitoring & Threat Detection</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <Activity className="w-8 h-8 text-blue-400" />
            <span className="text-2xl font-bold text-blue-400">{logs.length}</span>
          </div>
          <div className="text-sm text-gray-400">Recent Events</div>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <AlertTriangle className="w-8 h-8 text-red-400" />
            <span className="text-2xl font-bold text-red-400">{stats.total_alerts}</span>
          </div>
          <div className="text-sm text-gray-400">Active Alerts</div>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <Zap className="w-8 h-8 text-yellow-400" />
            <span className="text-2xl font-bold text-yellow-400">
              {stats.ml_trained ? 'ACTIVE' : 'TRAINING'}
            </span>
          </div>
          <div className="text-sm text-gray-400">ML Detection</div>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-8 h-8 text-green-400" />
            <span className="text-2xl font-bold text-green-400">
              {barData.reduce((sum, item) => sum + item.count, 0)}
            </span>
          </div>
          <div className="text-sm text-gray-400">Total Events</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <Eye className="w-5 h-5 text-blue-400" />
            Events by Source
          </h2>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="source" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#fff' }}
              />
              <Bar dataKey="count" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-red-400" />
            Severity Distribution
          </h2>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#6b7280'} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ backgroundColor: '#1f2937', border: '1px solid #374151' }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4 text-red-400">🚨 Recent Alerts</h2>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {recentAlerts.length === 0 ? (
              <div className="text-gray-500 text-center py-8">No alerts detected</div>
            ) : (
              recentAlerts.map((alert, idx) => (
                <div key={idx} className="bg-gray-900 border border-red-900/50 rounded p-4">
                  <div className="flex items-start justify-between mb-2">
                    <span className="text-xs text-gray-500">
                      {new Date(alert.timestamp).toLocaleString()}
                    </span>
                    <span className={`text-xs px-2 py-1 rounded ${
                      alert.analysis?.risk_level === 'high' ? 'bg-red-900 text-red-200' :
                      alert.analysis?.risk_level === 'medium' ? 'bg-yellow-900 text-yellow-200' :
                      'bg-blue-900 text-blue-200'
                    }`}>
                      {alert.analysis?.risk_level?.toUpperCase() || 'UNKNOWN'}
                    </span>
                  </div>
                  <div className="text-sm text-gray-300 mb-2">
                    {alert.event?.message || 'No message'}
                  </div>
                  <div className="text-xs text-gray-500">
                    Score: {alert.analysis?.ml_anomaly_score || 0}/100
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="bg-gray-800 border border-gray-700 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4 text-blue-400">📊 Live Event Stream</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {recentLogs.map((log, idx) => {
              const source = log._source;
              return (
                <div key={idx} className="bg-gray-900 border border-gray-700 rounded p-3 text-sm">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-gray-400 text-xs">
                      {new Date(source.timestamp).toLocaleTimeString()}
                    </span>
                    <span className={`text-xs px-2 py-0.5 rounded ${
                      source.severity === 'critical' ? 'bg-red-900 text-red-200' :
                      source.severity === 'warning' ? 'bg-yellow-900 text-yellow-200' :
                      'bg-blue-900 text-blue-200'
                    }`}>
                      {source.source}
                    </span>
                  </div>
                  <div className="text-gray-300 text-xs">
                    {source.message}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <div className="mt-8 text-center text-gray-500 text-sm">
        <div className="flex items-center justify-center gap-2">
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
          System Online • Updates every 3s
        </div>
      </div>
    </div>
  );
}
