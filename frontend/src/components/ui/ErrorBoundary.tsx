import React from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || "Unexpected rendering error." };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          className="min-h-[60vh] flex items-center justify-center p-6"
        >
          <div className="re-card p-8 max-w-md text-center space-y-3">
            <AlertTriangle className="w-10 h-10 text-[#A64B2A] mx-auto" />
            <h2 className="font-editorial text-3xl text-[#102B20]">Something interrupted this view</h2>
            <p className="text-xs text-[#5C635C]">{this.state.message}</p>
            <button
              onClick={() => {
                this.setState({ hasError: false, message: "" });
                window.location.reload();
              }}
              className="px-5 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold inline-flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" /> Reload View
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
