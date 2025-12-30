import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid
} from "recharts";

export default function DistributionChart({ data, onSelect }) {
  if (!data) {
    return <p className="text-gray-400">No distribution data</p>;
  }

  const chartData = [
    { label: "positive", count: data.positive, color: "#16a34a" },
    { label: "neutral", count: data.neutral, color: "#6b7280" },
    { label: "negative", count: data.negative, color: "#dc2626" }
  ];

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="label" />
        <YAxis />
        <Tooltip />

        <Bar
          dataKey="count"
          onClick={(e) => onSelect?.(e.label)}
        >
          {chartData.map((entry, index) => (
            <cell
              key={`cell-${index}`}
              fill={entry.color}
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
