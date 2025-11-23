import React from 'react';
import { useGameStore } from '../store/gameStore';
import { MapPin } from 'lucide-react';

function ScenePanel() {
  const { scenes, selectedScene, setSelectedScene } = useGameStore();

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">🏛️ 场景列表</h2>

      {scenes.length === 0 && (
        <div className="text-center text-gray-500 py-8">
          <p>当前幕没有可调查的场景</p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {scenes.map((scene) => (
          <div
            key={scene.scene_id}
            onClick={() => setSelectedScene(scene)}
            className={`p-6 rounded-lg border-2 cursor-pointer transition-all ${
              selectedScene?.scene_id === scene.scene_id
                ? 'border-green-500 bg-green-900/20'
                : 'border-gray-700 hover:border-gray-600'
            }`}
          >
            <div className="flex items-start justify-between mb-3">
              <h3 className="text-xl font-bold">{scene.name}</h3>
              <MapPin
                className={
                  selectedScene?.scene_id === scene.scene_id
                    ? 'text-green-500'
                    : 'text-gray-500'
                }
                size={24}
              />
            </div>

            <div className="text-sm text-gray-300 mb-3">
              {scene.description}
            </div>

            {scene.investigable_items && scene.investigable_items.length > 0 && (
              <div className="text-sm">
                <span className="text-gray-400">可调查物品: </span>
                <span className="text-yellow-400">
                  {scene.investigable_items.join(', ')}
                </span>
              </div>
            )}

            {selectedScene?.scene_id === scene.scene_id && (
              <div className="mt-4 pt-4 border-t border-gray-700">
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    // 切换到聊天标签
                    document.querySelector('[data-tab="chat"]')?.click();
                  }}
                  className="w-full py-2 bg-green-600 hover:bg-green-700 rounded-lg transition-colors"
                >
                  开始调查
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default ScenePanel;
