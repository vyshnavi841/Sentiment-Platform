import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid
} from "recharts";

export default function SentimentChart({ data, onSelect }) {
  if (!data || data.length === 0) {
    return <p className="text-gray-400">No trend data</p>;
  }

  // Normalize backend aggregate data
  const chartData = data.map(d => ({
    time: d.timestamp.slice(11, 16),
    positive: d.positive_count || 0,
    neutral: d.neutral_count || 0,
    negative: d.negative_count || 0
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="time" />
        <YAxis />
        <Tooltip />
        <Legend />

        <Line
          type="monotone"
          dataKey="positive"
          stroke="#16a34a"
          strokeWidth={2}
          dot={false}
          onClick={() => onSelect?.("positive")}
        />

        <Line
          type="monotone"
          dataKey="neutral"
          stroke="#6b7280"
          strokeWidth={2}
          dot={false}
          onClick={() => onSelect?.("neutral")}
        />

        <Line
          type="monotone"
          dataKey="negative"
          stroke="#dc2626"
          strokeWidth={2}
          dot={false}
          onClick={() => onSelect?.("negative")}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
