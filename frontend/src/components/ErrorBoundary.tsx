import React from 'react'

interface ErrorBoundaryProps {
  children: React.ReactNode
  onReset?: () => void
  fallback?: React.ReactNode
}

interface ErrorBoundaryState {
  error: Error | null
}

export class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { error: null }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { error }
  }

  private handleReset = (): void => {
    this.setState({ error: null })
    this.props.onReset?.()
  }

  render(): React.ReactNode {
    if (this.state.error) {
      if (this.props.fallback !== undefined) {
        return this.props.fallback
      }
      return (
        <section className="error-panel" role="alert">
          <h2 className="error-panel__title">Impossibile completare il caricamento</h2>
          <p className="error-panel__message">{this.state.error.message}</p>
          <button type="button" className="btn btn--primary" onClick={this.handleReset}>
            Riprova
          </button>
        </section>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary
