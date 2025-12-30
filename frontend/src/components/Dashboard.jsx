import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { motion } from 'framer-motion';

const COLORS = ['#10b981', '#ef4444', '#6b7280'];

const Dashboard = () => {
  const [distribution, setDistribution] = useState({ positive: 1250, negative: 320, neutral: 680, total: 2250 });
  const [trendData, setTrendData] = useState([]);
  const [recentPosts, setRecentPosts] = useState([]);
  const [timeRange, setTimeRange] = useState('24h');
  const [lastUpdate, setLastUpdate] = useState('');

  useEffect(() => {
    const updateData = () => {
      setDistribution({ 
        positive: 1250 + Math.floor(Math.random() * 50), 
        negative: 320 + Math.floor(Math.random() * 20), 
        neutral: 680 + Math.floor(Math.random() * 30), 
        total: 2250 
      });
      setTrendData(Array.from({length: 24}, (_, i) => ({
        timestamp: `2025-12-30T${(24-i).toString().padStart(2,'0')}:00:00Z`,
        positivecount: 40 + Math.floor(Math.random() * 20),
        negativecount: 10 + Math.floor(Math.random() * 8),
        neutralcount: 25 + Math.floor(Math.random() * 15)
      })));
      setRecentPosts([
        {postid: '1', content: "Absolutely love this AI tool! 🚀", source: 'reddit', author: 'user123', sentimentlabel: 'positive'},
        {postid: '2', content: "Terrible experience 😡", source: 'twitter', author: 'user456', sentimentlabel: 'negative'},
        {postid: '3', content: "Just tried the new feature", source: 'facebook', author: 'user789', sentimentlabel: 'neutral'},
      ]);
      setLastUpdate(new Date().toLocaleTimeString());
    };
    updateData();
    const interval = setInterval(updateData, 3000);
    return () => clearInterval(interval);
  }, []);

  const pieData = [
    { name: 'Positive', value: distribution.positive, fill: '#10b981' },
    { name: 'Negative', value: distribution.negative, fill: '#ef4444' },
    { name: 'Neutral', value: distribution.neutral, fill: '#6b7280' }
  ].filter(item => item.value > 0);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
          <h1 className="text-5xl font-bold bg-gradient-to-r from-emerald-400 to-blue-400 bg-clip-text text-transparent mb-4">
            Sentiment Analytics
          </h1>
          <div className="flex gap-4 text-sm">
            <span className="px-3 py-1 bg-emerald-500/20 text-emerald-400 rounded-full">🔴 Live</span>
            <span>Last update: {lastUpdate}</span>
          </div>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} 
              className="bg-white/5 backdrop-blur-xl rounded-2xl p-6 border border-white/10">
              <h3 className="text-xl font-bold mb-6">Sentiment Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie data={pieData} cx="50%" cy="50%" outerRadius={80} dataKey="value">
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} strokeWidth={3} stroke="white" />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </motion.div>

            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} 
              className="bg-white/5 backdrop-blur-xl rounded-2xl p-6 border border-white/10">
              <h3 className="text-xl font-bold mb-6">Trend - Last 24 Hours</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trendData}>
                  <CartesianGrid vertical={false} stroke="rgba(255,255,255,0.1)" />
                  <XAxis dataKey="timestamp" tickFormatter={(v) => v.slice(11,16)} />
                  <YAxis />
                  <Tooltip />
                  <Line type="monotone" dataKey="positivecount" stroke="#10b981" strokeWidth={3} />
                  <Line type="monotone" dataKey="negativecount" stroke="#ef4444" strokeWidth={3} />
                  <Line type="monotone" dataKey="neutralcount" stroke="#6b7280" strokeWidth={3} />
                </LineChart>
              </ResponsiveContainer>
            </motion.div>
          </div>

          <div className="space-y-6">
            <motion.div className="bg-emerald-500/20 backdrop-blur-xl rounded-2xl p-6 border border-emerald-500/30">
              <h4 className="text-lg mb-2">Total Posts</h4>
              <div className="text-3xl font-bold text-emerald-400">{distribution.total.toLocaleString()}</div>
            </motion.div>

            <motion.div className="bg-orange-500/20 backdrop-blur-xl rounded-2xl p-6 border border-orange-500/30">
              <h4 className="text-lg mb-2">Negative Ratio</h4>
              <div className="text-3xl font-bold text-orange-400">
                {((distribution.negative / distribution.total) * 100).toFixed(1)}%
              </div>
            </motion.div>

            <motion.div className="bg-white/5 backdrop-blur-xl rounded-2xl p-6 border border-white/10 h-80 overflow-y-auto">
              <h3 className="text-xl font-bold mb-4">Recent Posts</h3>
              <div className="space-y-3">
                {recentPosts.map((post) => (
                  <div key={post.postid} className="p-3 bg-white/5 rounded-xl hover:bg-white/10">
                    <div className="flex items-start gap-3">
                      <div className={`w-3 h-3 rounded-full mt-1 ${
                        post.sentimentlabel === 'positive' ? 'bg-emerald-400' :
                        post.sentimentlabel === 'negative' ? 'bg-red-400' : 'bg-gray-400'
                      }`} />
                      <div>
                        <p className="text-sm mb-1">{post.content}</p>
                        <div className="text-xs opacity-75">
                          <span className="px-2 py-1 bg-black/30 rounded-full">{post.source}</span>
                          <span>@{post.author}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
