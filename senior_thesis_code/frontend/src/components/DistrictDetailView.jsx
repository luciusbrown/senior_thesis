import React, { useEffect } from 'react'
import { useMapStore } from '@/store'
import { getDistrict } from '@/api/client'

const DistrictDetailView = () => {
  const { selectedDistrict, districtDetails, loadingDetails, clearSelection, setDistrictDetails } =
    useMapStore()

  useEffect(() => {
    if (!selectedDistrict) return

    const fetchDetails = async () => {
      try {
        const data = await getDistrict(selectedDistrict)
        setDistrictDetails(data)
      } catch (error) {
        console.error('Failed to fetch district details:', error)
      }
    }

    fetchDetails()
  }, [selectedDistrict, setDistrictDetails])

  return (
    <div className="absolute right-4 top-4 bg-white rounded shadow-lg p-6 w-80 max-h-96 overflow-y-auto">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-bold">District Details</h2>
        <button
          onClick={clearSelection}
          className="text-gray-500 hover:text-gray-700 text-xl"
        >
          ✕
        </button>
      </div>

      {loadingDetails ? (
        <div className="space-y-3">
          <div className="h-4 bg-gray-200 rounded animate-pulse"></div>
          <div className="h-4 bg-gray-200 rounded animate-pulse w-5/6"></div>
          <div className="h-4 bg-gray-200 rounded animate-pulse w-4/6"></div>
        </div>
      ) : districtDetails ? (
        <div className="space-y-4">
          <div>
            <p className="text-sm text-gray-600">District ID</p>
            <p className="font-semibold text-gray-800">
              {districtDetails.id}
            </p>
          </div>

          <div>
            <p className="text-sm text-gray-600">Fairness Score</p>
            <div className="flex items-center gap-2">
              <div
                className="w-8 h-8 rounded"
                style={{
                  backgroundColor: `hsl(${
                    districtDetails.fairness_score * 120
                  }, 100%, 50%)`,
                }}
              ></div>
              <p className="font-semibold text-gray-800">
                {(districtDetails.fairness_score * 100).toFixed(1)}%
              </p>
            </div>
          </div>

          <div className="border-t pt-4">
            <p className="font-semibold text-gray-800 mb-3">Geometric Metrics</p>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Reock Score:</span>
                <span className="font-medium">
                  {districtDetails.reock_score?.toFixed(3) || 'N/A'}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Convex Hull Ratio:</span>
                <span className="font-medium">
                  {districtDetails.convex_hull_ratio?.toFixed(3) || 'N/A'}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Polsby-Popper:</span>
                <span className="font-medium">
                  {districtDetails.polsby_popper?.toFixed(3) || 'N/A'}
                </span>
              </div>
            </div>
          </div>

          {districtDetails.cnn_prediction && (
            <div className="border-t pt-4">
              <p className="font-semibold text-gray-800 mb-2">ML Prediction</p>
              <div className="bg-blue-50 p-3 rounded">
                <p className="text-sm text-gray-700">
                  <span className="font-medium">Prediction:</span>{' '}
                  {districtDetails.cnn_prediction}
                </p>
                <p className="text-sm text-gray-700">
                  <span className="font-medium">Confidence:</span>{' '}
                  {(districtDetails.cnn_confidence * 100).toFixed(1)}%
                </p>
              </div>
            </div>
          )}
        </div>
      ) : (
        <p className="text-gray-600">No details available</p>
      )}
    </div>
  )
}

export default DistrictDetailView
