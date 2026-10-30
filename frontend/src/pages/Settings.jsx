import { useEffect, useState } from 'react';
import { Settings, Database, Server, Cpu, RefreshCw } from 'lucide-react';

/**
 * Ayarlar: değerler backend'in /api/config ucundan okunur. Sabit yol
 * göstermek yanıltıcıydı (GPU derlemesi /usr/bin'de değil); tek kaynak
 * çalışan yapılandırma.
 */
export default function SettingsPage() {
  const [cfg, setCfg] = useState(null);
  const [error, setError] = useState('');

  const load = async () => {
    try {
      const res = await fetch('/api/config');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setCfg(await res.json());
      setError('');
    } catch (e) {
      setError(e.message || 'Yapılandırma okunamadı');
    }
  };

  useEffect(() => {
    load();
  }, []);

  const Row = ({ label, value, hint }) => (
    <div className="space-y-1">
      <div className="text-xs uppercase tracking-wide text-muted-foreground">{label}</div>
      <div className="font-mono text-sm break-all rounded-md border border-border bg-secondary/40 px-3 py-2">
        {value || '—'}
      </div>
      {hint && <div className="text-[11px] text-muted-foreground/80">{hint}</div>}
    </div>
  );

  const Card = ({ icon: Icon, title, children }) => (
    <div className="rounded-xl border border-border bg-card p-5 space-y-4">
      <h3 className="flex items-center gap-2 font-semibold">
        <Icon className="h-4 w-4 text-primary" />
        {title}
      </h3>
      {children}
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Settings className="h-5 w-5" />
          <h1 className="text-2xl font-bold">Ayarlar</h1>
        </div>
        <button
          onClick={load}
          className="flex items-center gap-2 rounded-lg border border-border px-3 py-1.5 text-sm hover:bg-secondary"
        >
          <RefreshCw className="h-3.5 w-3.5" /> Yenile
        </button>
      </div>

      <p className="text-muted-foreground text-sm">
        Bu sayfa çalışan yapılandırmayı gösterir. Değerler <code>backend/.env</code> veya ortam
        değişkenleriyle (<code>MODELS_DIR</code>, <code>LLAMA_SERVER_PATH</code>, …) değiştirilir;
        değişiklikten sonra backend'i yeniden başlatın.
      </p>

      {error && (
        <div className="rounded-lg border border-destructive/40 bg-destructive/10 px-3 py-2 text-sm">
          {error}
        </div>
      )}

      <div className="grid gap-6 md:grid-cols-2">
        <Card icon={Server} title="llama.cpp İkilleri">
          <Row label="llama-server" value={cfg?.llama_server_path} hint="GPU derlemesi (Vulkan/ROCm) otomatik seçilir" />
          <Row label="llama-quantize" value={cfg?.llama_quantize_path} />
          <Row label="llama-bench" value={cfg?.llama_bench_path} />
        </Card>

        <Card icon={Database} title="Model Dizini">
          <Row label="Ana GGUF klasörü" value={cfg?.models_dir} />
          <Row
            label="llama-server port aralığı"
            value={cfg ? `${cfg.server_port_start}+ (host ${cfg.llama_server_host})` : null}
            hint="Her model kendi süreci ve portu ile çalışır"
          />
        </Card>

        <Card icon={Cpu} title="Telemetri">
          <Row label="Örnekleme aralığı" value={cfg ? `${cfg.telemetry_interval} s` : null} />
          <Row label="WebSocket kanalları" value="/ws/hardware · /ws/logs/{model}" />
        </Card>

        <Card icon={Settings} title="Sürüm">
          <Row label="Uygulama" value={cfg?.app_name} />
          <Row label="Sürüm" value={cfg?.version} />
          <Row label="Backend" value={cfg ? `FastAPI · port ${cfg.backend_port} (SPA aynı porttan)` : null} />
        </Card>
      </div>
    </div>
  );
}
