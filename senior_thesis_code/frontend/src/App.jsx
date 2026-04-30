import React from 'react'
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import MapExplorer from '@/components/MapExplorer'
import AnalysisDashboard from '@/components/AnalysisDashboard'
import VotingArena from '@/components/VotingArena'

const App = () => {
  return (
    <BrowserRouter>
      <div className="flex flex-col h-screen">
        <nav className="bg-white/80 backdrop-blur-md border-b border-slate-200 sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-20">
              <Link to="/" className="flex items-center gap-3 hover:opacity-80 transition-opacity">
                <div className="text-3xl">🗺️</div>
                <h1 className="text-2xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600 tracking-tight">
                  Gerrymandering ID
                </h1>
              </Link>

              <div className="flex gap-8">
                <NavLink to="/map">Explorer</NavLink>
                <NavLink to="/analyze">ML Analysis</NavLink>
                <NavLink to="/game">Voting Game</NavLink>
              </div>
            </div>
          </div>
        </nav>

        <main className="flex-1 overflow-y-auto bg-slate-50/50">
          <Routes>
            <Route path="/map" element={<MapExplorer />} />
            <Route path="/analyze" element={<AnalysisDashboard />} />
            <Route path="/game" element={<VotingArena />} />
            <Route path="/" element={<HomePage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

const NavLink = ({ to, children }) => (
  <Link
    to={to}
    className="text-slate-600 hover:text-indigo-600 font-semibold tracking-wide transition-colors"
  >
    {children}
  </Link>
)

const HomePage = () => (
  <div className="min-h-full py-20 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-blue-100 via-white to-slate-100 flex items-center justify-center px-4">
    <div className="text-center max-w-4xl">
      <div className="text-7xl mb-8 animate-bounce">🗳️</div>
      <h1 className="text-6xl font-extrabold text-slate-900 mb-6 tracking-tight leading-tight">
        Gerrymandering <br/>
        <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">
          Identification Platform
        </span>
      </h1>
      <p className="text-2xl text-slate-600 mb-12 max-w-2xl mx-auto leading-relaxed">
        Explore voting districts, analyze new maps with our ML model, and
        test your understanding by voting on real districts.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-16">
        <Feature
          icon="🗺️"
          title="Explorer"
          description="View all districts and see their fairness scores based on geometric properties"
          href="/map"
        />
        <Feature
          icon="📊"
          title="Analysis"
          description="Upload your own districts for an ML analysis"
          href="/analyze"
        />
        <Feature
          icon="🎮"
          title="Voting Game"
          description="Test your understanding by voting on real districts"
          href="/game"
        />
      </div>

      <div className="bg-white/80 backdrop-blur rounded-2xl shadow-xl border border-slate-100 p-10 text-left">
        <h2 className="text-3xl font-extrabold text-slate-900 mb-6">
          About Gerrymandering
        </h2>
        <p className="text-lg text-slate-700 leading-relaxed">
          Gerrymandering is the manipulation of electoral district boundaries to
          favor one political party. This platform uses machine learning and
          geometric algorithms to identify and categorize potentially unfair
          districts. By exploring, analyzing, and voting on districts, you directly
          advance research on mathematical fairness in representation.
        </p>
      </div>
    </div>
  </div>
)

const Feature = ({ icon, title, description, href }) => (
  <Link
    to={href}
    className="group bg-white rounded-2xl shadow-sm border border-slate-100 hover:shadow-xl hover:-translate-y-1 transition-all duration-300 p-8 text-center"
  >
    <div className="text-5xl mb-6 transform group-hover:scale-110 transition-transform duration-300">{icon}</div>
    <h3 className="text-xl font-extrabold text-slate-900 mb-3">{title}</h3>
    <p className="text-slate-600 leading-relaxed">{description}</p>
  </Link>
)

export default App
