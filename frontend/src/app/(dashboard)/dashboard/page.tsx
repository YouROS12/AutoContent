"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api-client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Package, FileText, Sparkles, TrendingUp } from "lucide-react";

export default function DashboardPage() {
  const { data: products } = useQuery({
    queryKey: ["products"],
    queryFn: () => api.products.list({ limit: 10 }),
  });

  const { data: content } = useQuery({
    queryKey: ["content"],
    queryFn: () => api.content.list({ limit: 10 }),
  });

  const stats = [
    {
      name: "Total Products",
      value: products?.data?.total || 0,
      icon: Package,
      color: "text-blue-600 bg-blue-100",
    },
    {
      name: "Content Created",
      value: content?.data?.total || 0,
      icon: FileText,
      color: "text-green-600 bg-green-100",
    },
    {
      name: "AI Generations",
      value: "24",
      icon: Sparkles,
      color: "text-purple-600 bg-purple-100",
    },
    {
      name: "Engagement Rate",
      value: "12.5%",
      icon: TrendingUp,
      color: "text-orange-600 bg-orange-100",
    },
  ];

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">
          Welcome back! Here's what's happening with your content.
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4 mb-8">
        {stats.map((stat) => (
          <Card key={stat.name}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                {stat.name}
              </CardTitle>
              <div className={`p-2 rounded-lg ${stat.color}`}>
                <stat.icon className="h-4 w-4" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stat.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Recent Content */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Content</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-sm text-gray-600">
            {content?.data?.items?.length > 0 ? (
              <div className="space-y-4">
                {content.data.items.map((item: any) => (
                  <div
                    key={item.id}
                    className="flex items-center justify-between border-b pb-4"
                  >
                    <div>
                      <p className="font-medium">{item.title || "Untitled"}</p>
                      <p className="text-xs text-gray-500">
                        {item.content_type} • {item.status}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p>No content created yet. Start by generating some content!</p>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
