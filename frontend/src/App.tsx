import { useState } from 'react'
import { Outlet, useLocation, useNavigate } from 'react-router-dom'
import { Layout, Menu } from 'antd'
import {
  BellOutlined,
  DashboardOutlined,
  FireOutlined,
  ReadOutlined,
  SettingOutlined,
  StarOutlined,
  WalletOutlined,
} from '@ant-design/icons'

const { Header, Sider, Content } = Layout

const menuItems = [
  { key: '/', icon: <DashboardOutlined />, label: '仪表盘' },
  { key: '/positions', icon: <WalletOutlined />, label: '持仓' },
  { key: '/watchlist', icon: <StarOutlined />, label: '自选' },
  { key: '/rules', icon: <BellOutlined />, label: '规则' },
  { key: '/news', icon: <ReadOutlined />, label: '资讯' },
  { key: '/hot', icon: <FireOutlined />, label: '热门' },
  { key: '/settings', icon: <SettingOutlined />, label: '设置' },
]

export default function App() {
  const navigate = useNavigate()
  const location = useLocation()
  const [collapsed, setCollapsed] = useState(false)

  const selectedKey =
    menuItems.find((it) => it.key !== '/' && location.pathname.startsWith(it.key))?.key ??
    (location.pathname === '/' ? '/' : '/')

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider collapsible collapsed={collapsed} onCollapse={setCollapsed}>
        <div
          style={{
            height: 32,
            margin: 16,
            color: '#fff',
            textAlign: 'center',
            fontWeight: 600,
            letterSpacing: 1,
          }}
        >
          {collapsed ? 'SB' : 'Stock Buddy'}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header style={{ background: '#fff', padding: '0 24px', fontSize: 16 }}>
          个人短线交易助手
        </Header>
        <Content style={{ margin: 16, padding: 24, background: '#fff', minHeight: 280 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
