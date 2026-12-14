import { useState } from 'react'

import {
  Layers,
  Menu,
  X,
  LogOut,
  UserRound,
} from 'lucide-react'

import {
  NavLink,
  Outlet,
  Link,
  useLocation,
} from 'react-router-dom'

import { useAuth } from '../../features/auth/useAuth'
import { useProfile } from '../../features/auth/useProfile'

import {
  navigationGroups,
  navigationItems,
} from '../../config/navigation'

export function AppLayout() {
  const [menuOpen, setMenuOpen] = useState(false)

  const { user, logout } = useAuth()
  const { profile } = useProfile()
  const location = useLocation()

  const currentPage = navigationItems.find(
    (item) => item.path === location.pathname
  )

  const displayName =
    profile.data?.full_name ||
    user?.email ||
    'User'

  return (
    <div className="min-h-screen bg-slate-950 text-white">

      {menuOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          onClick={() => setMenuOpen(false)}
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-800 bg-slate-900 transition-transform lg:translate-x-0 ${
          menuOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >

        <div className="flex h-20 shrink-0 items-center justify-between border-b border-slate-800 px-5">

          <Link
            to="/dashboard"
            onClick={() => setMenuOpen(false)}
            className="flex items-center gap-3"
          >
            <Layers size={28} className="text-blue-400" />

            <span className="text-xl font-bold">
              SkillMirror
            </span>
          </Link>

          <button
            type="button"
            aria-label="Close menu"
            onClick={() => setMenuOpen(false)}
            className="text-slate-400 lg:hidden"
          >
            <X size={20} />
          </button>

        </div>

        <nav className="flex-1 overflow-y-auto p-3">

          {navigationGroups.map((group) => (
            <section
              key={group.title}
              className="mb-6"
            >

              <p className="mb-2 px-3 text-[10px] font-semibold uppercase tracking-widest text-slate-500">
                {group.title}
              </p>

              <div className="space-y-1">

                {group.items.map((item) => (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    onClick={() => setMenuOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition ${
                        isActive
                          ? 'bg-blue-500/15 font-medium text-blue-400'
                          : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                      }`
                    }
                  >
                    <item.icon size={18} />
                    {item.label}
                  </NavLink>
                ))}

              </div>

            </section>
          ))}

        </nav>

        <div className="shrink-0 space-y-2 border-t border-slate-800 p-4">

          <NavLink
            to="/profile"
            onClick={() => setMenuOpen(false)}
            className="flex items-center gap-3 rounded-lg p-2 text-sm text-slate-300 hover:bg-slate-800"
          >
            <UserRound size={18} />
            My profile
          </NavLink>

          <button
            type="button"
            onClick={logout}
            className="flex w-full items-center gap-3 rounded-lg p-2 text-left text-sm text-slate-400 hover:bg-red-500/10 hover:text-red-400"
          >
            <LogOut size={18} />
            Sign out
          </button>

        </div>

      </aside>

      <div className="lg:pl-64">

        <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-800 bg-slate-950/95 px-5 backdrop-blur lg:px-8">

          <div className="flex items-center gap-4">

            <button
              type="button"
              aria-label="Open navigation"
              onClick={() => setMenuOpen(true)}
              className="text-slate-400 lg:hidden"
            >
              <Menu size={24} />
            </button>

            <div>
              <p className="text-xs text-slate-500">
                Career workspace
              </p>

              <h1 className="mt-1 font-semibold">
                {currentPage?.label ?? 'My profile'}
              </h1>
            </div>

          </div>

          <Link
            to="/profile"
            className="flex items-center gap-3"
          >
            <div className="hidden text-right sm:block">

              <p className="max-w-48 truncate text-sm font-medium">
                {displayName}
              </p>

              <p className="text-xs text-slate-500">
                My account
              </p>

            </div>

            <div className="flex h-10 w-10 items-center justify-center rounded-full border border-blue-500/30 bg-blue-500/10 font-semibold text-blue-400">
              {displayName.charAt(0).toUpperCase()}
            </div>

          </Link>

        </header>

        <div className="mx-auto max-w-7xl p-5 lg:p-8">
          <Outlet />
        </div>

      </div>

    </div>
  )
}
