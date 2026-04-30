import React, { useState } from 'react'
import { useAnalysisStore } from '@/store'

const ImageUploader = () => {
  const { file, loading, error, classifyImage, setFile, resetResult } =
    useAnalysisStore()
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(e.type !== 'dragleave')
  }

  const validateFile = (f) => {
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg']
    const maxSize = 5 * 1024 * 1024 // 5MB

    if (!validTypes.includes(f.type)) {
      return {
        valid: false,
        error: 'Please upload a PNG or JPEG image',
      }
    }

    if (f.size > maxSize) {
      return {
        valid: false,
        error: 'File must be smaller than 5MB',
      }
    }

    return { valid: true }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    const droppedFiles = e.dataTransfer.files
    if (droppedFiles.length > 0) {
      const f = droppedFiles[0]
      const validation = validateFile(f)
      if (validation.valid) {
        resetResult()
        setFile(f)
      }
    }
  }

  const handleInputChange = (e) => {
    const f = e.target.files?.[0]
    if (f) {
      const validation = validateFile(f)
      if (validation.valid) {
        resetResult()
        setFile(f)
      }
    }
  }

  const handleUpload = async () => {
    if (!file) return
    await classifyImage(file)
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-8">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Upload Image</h2>

      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className={`relative border-2 border-dashed rounded-lg p-8 transition-colors ${
          dragActive
            ? 'border-blue-500 bg-blue-50'
            : 'border-gray-300 bg-gray-50'
        }`}
      >
        <input
          type="file"
          accept="image/png,image/jpeg,.jpg,.png"
          onChange={handleInputChange}
          disabled={loading}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        />

        <div className="text-center pointer-events-none">
          <div className="mb-4 text-5xl">📸</div>
          <p className="text-lg font-semibold text-gray-800 mb-2">
            Drag and drop your image here
          </p>
          <p className="text-sm text-gray-600 mb-4">
            or click to browse (PNG, JPEG - max 5MB)
          </p>
        </div>
      </div>

      {file && (
        <div className="mt-6">
          <div className="bg-gray-50 p-4 rounded-lg mb-4">
            <p className="text-sm text-gray-600 mb-2">Selected File:</p>
            <p className="font-semibold text-gray-800 truncate">{file.name}</p>
            <p className="text-xs text-gray-500 mt-1">
              {(file.size / 1024).toFixed(1)} KB
            </p>
          </div>

          <button
            onClick={handleUpload}
            disabled={loading}
            className={`w-full py-3 px-4 rounded-lg font-semibold text-white transition-colors ${
              loading
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-blue-600 hover:bg-blue-700 active:bg-blue-800'
            }`}
          >
            {loading ? (
              <span className="flex items-center justify-center gap-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                Analyzing...
              </span>
            ) : (
              'Analyze District'
            )}
          </button>
        </div>
      )}

      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-800">{error}</p>
        </div>
      )}

      <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
        <p className="text-sm text-blue-800">
          <span className="font-semibold">Tip:</span> Upload high-resolution
          maps for better accuracy. The analysis typically completes within 10
          seconds.
        </p>
      </div>
    </div>
  )
}

export default ImageUploader
