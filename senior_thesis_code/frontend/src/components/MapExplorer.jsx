import React, { useState, useEffect } from 'react'
import { useMapStore } from '@/store'
import DistrictDetailView from '@/components/DistrictDetailView'
import { getDistricts } from '@/api/client'
import { getFairnessColor, getFairnessLabel } from '@/utils/fairness'

const MapExplorer = () => {
  const { selectedDistrict, selectDistrict, clearSelection } = useMapStore()
  const [filter, setFilter] = useState('all')
  const [districtsList, setDistrictsList] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchDistricts = async () => {
      try {
        const data = await getDistricts()
        setDistrictsList(data.districts || [])
        setLoading(false)
      } catch (error) {
        console.error('Failed to fetch districts:', error)
        setLoading(false)
      }
    }
    fetchDistricts()
  }, [])

  const filteredDistricts = districtsList.filter((d) => {
    if (filter === 'all') return true
    if (filter === 'gerrymandered') return d.fairness_score < 0.35
    if (filter === 'moderate') return d.fairness_score >= 0.35 && d.fairness_score < 0.65
    if (filter === 'fair') return d.fairness_score >= 0.65
    return true
  })

  return (
    <div className="max-w-[1400px] mx-auto px-4 py-8 flex flex-col gap-8">
      {/* Explanations Header Block */}
      <div className="bg-white/90 backdrop-blur rounded-3xl shadow-sm border border-slate-200 p-8">
        <h2 className="text-3xl font-extrabold text-slate-900 mb-8">Metrics & Fairness Guide</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
          <div>
            <h3 className="text-xl font-bold text-slate-800 mb-4 border-b border-slate-100 pb-2">Mathematical Compactness</h3>
            <div className="space-y-4 text-base text-slate-600">
              <p><strong className="text-slate-900">Reock Score:</strong> Compares the district's area against the area of the smallest circle that can encompass it.</p>
              <p><strong className="text-slate-900">Convex Hull Ratio:</strong> Compares the district's area to the area of a tightly stretched polygon connecting its outermost points.</p>
              <p><strong className="text-slate-900">Polsby-Popper:</strong> Assesses compactness by calculating 4π * Area / Perimeter².</p>
            </div>
          </div>
          <div>
            <h3 className="text-xl font-bold text-slate-800 mb-4 border-b border-slate-100 pb-2">Classification Thresholds</h3>
            <div className="space-y-4 text-base text-slate-600">
              <div className="flex items-start gap-4">
                <div className="w-5 h-5 rounded-full bg-green-500 mt-0.5 shrink-0 shadow-sm border border-green-600/20"></div>
                <p><strong className="text-slate-900">Fair (65-100%):</strong> Shapes are largely compact and mathematically coherent. They are less likely to have been manipulated.</p>
              </div>
              <div className="flex items-start gap-4">
                <div className="w-5 h-5 rounded-full bg-amber-400 mt-0.5 shrink-0 shadow-sm border border-amber-500/20"></div>
                <p><strong className="text-slate-900">Moderate (35-64%):</strong> Shapes exhibit irregular tentacles or indentations. This could be due to natural geography or mild political cracking.</p>
              </div>
              <div className="flex items-start gap-4">
                <div className="w-5 h-5 rounded-full bg-red-500 mt-0.5 shrink-0 shadow-sm border border-red-600/20"></div>
                <p><strong className="text-slate-900">Likely Gerrymandered (0-34%):</strong> Shapes are highly sprawling, fractured, or unnatural. They are statistically indicative of partisan packing or cracking.</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-col lg:flex-row gap-8 mb-10 items-start">
      {/* Districts Grid */}
      <div className="flex-1 bg-white/70 backdrop-blur border border-slate-200 rounded-3xl p-8 shadow-sm">
        <div className="mb-8 flex flex-col md:flex-row md:items-center justify-between gap-6">
          <h1 className="text-3xl font-extrabold text-slate-900">District Explorer</h1>
          
          <div className="flex flex-wrap gap-2 bg-slate-100 md:bg-white/50 p-2 rounded-2xl border border-slate-100">

            {['all', 'gerrymandered', 'moderate', 'fair'].map((f) => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`px-5 py-2.5 rounded-xl font-bold text-sm transition-all duration-300 ${
                  filter === f
                    ? 'bg-white text-indigo-600 shadow-sm ring-1 ring-slate-200'
                    : 'text-slate-500 hover:bg-white/60 hover:text-slate-900'
                }`}
              >
                {f.charAt(0).toUpperCase() + f.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-2 2xl:grid-cols-3 gap-6 pb-6">
          {filteredDistricts.map((district) => (
            <button
              key={district.id}
              onClick={() => selectDistrict(district.id)}
              className={`px-8 py-8 rounded-3xl text-left transition-all duration-300 ${
                selectedDistrict === district.id
                  ? 'ring-2 ring-indigo-500 shadow-xl bg-indigo-50/30 scale-[1.02] border-indigo-200'
                  : 'bg-white shadow-sm border border-slate-100 hover:shadow-xl hover:-translate-y-1'
              }`}
            >
              <div className="flex items-start justify-between mb-6">
                <div className="pt-1">
                  <p className="font-extrabold text-xl text-slate-900 mb-1">{district.id}</p>
                  <p className="text-sm font-semibold text-slate-500">
                    State: {district.state} | District: {district.number}
                  </p>
                </div>
                <div className="flex flex-col items-center gap-3">
                  {district.imageUrl && (
                    <div className="bg-slate-50 border border-slate-100 p-2 py-3 rounded-2xl">
                      <img src={district.imageUrl} alt={district.id} className="w-16 h-16 object-contain mix-blend-multiply opacity-90" />
                    </div>
                  )}
                  <div
                    className={`w-full py-1.5 rounded-lg flex items-center justify-center text-white text-xs font-extrabold shadow-sm ${getFairnessColor(
                      district.fairness_score
                    )}`}
                  >
                    {(district.fairness_score * 100).toFixed(0)}%
                  </div>
                </div>
              </div>
              <p className="text-sm font-bold text-slate-600 bg-slate-50 border border-slate-100 inline-block px-4 py-1.5 rounded-full">{getFairnessLabel(district.fairness_score)}</p>
            </button>
          ))}
        </div>

        {filteredDistricts.length === 0 && (
          <div className="text-center py-12">
            <p className="text-gray-500 text-lg">No districts match this filter</p>
          </div>
        )}
      </div>

      {/* Detail Panel */}
      {selectedDistrict ? (
        <div className="w-full lg:w-96 shrink-0 lg:sticky lg:top-28 text-left">
          <DistrictDetailView />
        </div>
      ) : (
        <div className="hidden lg:flex w-96 flex-col gap-6 shrink-0 lg:sticky lg:top-28 text-left">
          <div className="bg-indigo-50/50 backdrop-blur border border-indigo-100 rounded-3xl p-8 shadow-sm">
            <div className="flex items-start gap-4">
              <div className="text-4xl">🪄</div>
              <div>
                <h4 className="font-extrabold text-xl text-indigo-900 mb-3">Interactive Analysis</h4>
                <p className="text-base text-indigo-800 leading-relaxed font-medium">
                  Click on any district card in the grid to view its full geometric breakdown, feature mapping, and predictive ML evaluations.
                </p>
              </div>
            </div>
          </div>
          
        </div>
      )}
      </div>
    </div>
  )
}

export default MapExplorer
