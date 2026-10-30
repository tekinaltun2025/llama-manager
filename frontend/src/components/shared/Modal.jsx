import { X } from 'lucide-react';

export function Modal({ isOpen, onClose, title, children }) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/60 z-50 flex items-center justify-center">
      <div className="bg-card rounded-lg shadow-xl w-full max-w-md m-4">
        <div className="flex items-center justify-between p-4 border-b">
          <h3 className="text-lg font-semibold">{title}</h3>
          <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="p-6">{children}</div>
      </div>
    </div>
  );
}

export function Slider({ label, value, onChange, min, max, step }) {
    return (
        <div>
            <label className="block text-sm font-medium text-muted-foreground">{label}: <span className="font-bold text-foreground">{value}</span></label>
            <input 
                type="range"
                min={min}
                max={max}
                step={step}
                value={value}
                onChange={e => onChange(parseInt(e.target.value))}
                className="w-full h-2 bg-secondary rounded-lg appearance-none cursor-pointer"
            />
        </div>
    )
}
