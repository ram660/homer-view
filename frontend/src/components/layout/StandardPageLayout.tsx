import React from 'react';
import { MainLayout } from './MainLayout';

interface StandardPageLayoutProps {
    title: string;
    subtitle?: string;
    header?: React.ReactNode;
    actions?: React.ReactNode;
    children: React.ReactNode;
    maxWidthClassName?: string; // e.g. "max-w-7xl", "max-w-4xl"
    showProjectSidebar?: boolean;
    showContextSidebar?: boolean;
}

export const StandardPageLayout: React.FC<StandardPageLayoutProps> = ({
    title,
    subtitle,
    header,
    actions,
    children,
    maxWidthClassName = 'max-w-7xl',
    showProjectSidebar = true,
    showContextSidebar = false,
}) => {
    return (
        <MainLayout showProjectSidebar={showProjectSidebar} showContextSidebar={showContextSidebar}>
            <div className="min-h-screen-minus-header bg-slate-50">
                <div className="bg-white border-b border-slate-200">
                    <div className={`${maxWidthClassName} mx-auto px-6 py-6`}>
                        <div className="flex items-start justify-between gap-6">
                            <div className="min-w-0">
                                <h1 className="text-3xl font-bold text-slate-900">{title}</h1>
                                {subtitle ? <p className="text-slate-600 mt-2">{subtitle}</p> : null}
                            </div>
                            {actions ? <div className="shrink-0">{actions}</div> : null}
                        </div>
                        {header ? <div className="mt-6">{header}</div> : null}
                    </div>
                </div>

                <div className={`${maxWidthClassName} mx-auto px-6 py-6`}>{children}</div>
            </div>
        </MainLayout>
    );
};
