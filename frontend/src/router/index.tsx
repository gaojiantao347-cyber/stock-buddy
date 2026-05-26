import { createBrowserRouter } from 'react-router-dom'
import App from '../App'
import Dashboard from '../views/Dashboard'
import Positions from '../views/Positions'
import Rules from '../views/Rules'
import StockDetail from '../views/StockDetail'
import Watchlist from '../views/Watchlist'

const Placeholder = ({ title }: { title: string }) => (
  <div style={{ color: '#666' }}>{title}（占位页）</div>
)

export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: <Dashboard /> },
      { path: 'positions', element: <Positions /> },
      { path: 'watchlist', element: <Watchlist /> },
      { path: 'stock/:code', element: <StockDetail /> },
      { path: 'rules', element: <Rules /> },
      { path: 'news', element: <Placeholder title="资讯" /> },
      { path: 'hot', element: <Placeholder title="热门" /> },
      { path: 'settings', element: <Placeholder title="设置" /> },
    ],
  },
])
