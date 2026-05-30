import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export function TrustGraph({ html }: { html: string }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Trust Graph</CardTitle>
        <CardDescription>High-risk agents and dangerous communication paths are highlighted.</CardDescription>
      </CardHeader>
      <CardContent>
        <iframe
          title="Trust graph"
          sandbox="allow-scripts allow-same-origin"
          srcDoc={html}
          className="h-[540px] w-full rounded-md border bg-slate-950"
        />
      </CardContent>
    </Card>
  );
}

