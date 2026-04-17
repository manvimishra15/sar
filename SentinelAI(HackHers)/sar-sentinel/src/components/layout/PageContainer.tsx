import { ReactNode } from "react";

interface PageContainerProps {
  title: string;
  subtitle?: string;
  children: ReactNode;
  action?: ReactNode;
}

export function PageContainer({ title, subtitle, children, action }: PageContainerProps) {
  return (
    <div className="flex-1 p-6 md:p-10 max-w-[1400px]">
      <div className="mb-8 flex items-start justify-between">
        <div>
          <h1 className="font-heading text-3xl md:text-4xl font-bold text-foreground">{title}</h1>
          {subtitle && <p className="mt-2 text-muted-foreground">{subtitle}</p>}
        </div>
        {action && <div>{action}</div>}
      </div>
      {children}
    </div>
  );
}
