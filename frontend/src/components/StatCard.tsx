interface StatCardProps {
  label: string;
  value: number;
  accent?: "default" | "danger" | "warning" | "success";
}

const accentClasses: Record<NonNullable<StatCardProps["accent"]>, string> = {
  default: "text-slate-100",
  danger: "text-red-400",
  warning: "text-amber-400",
  success: "text-emerald-400",
};

export default function StatCard({ label, value, accent = "default" }: StatCardProps) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <p className="text-sm text-slate-400">{label}</p>
      <p className={`mt-2 text-3xl font-semibold ${accentClasses[accent]}`}>
        {value.toLocaleString()}
      </p>
    </div>
  );
}