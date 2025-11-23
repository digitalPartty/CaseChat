import React from 'react';
import { useGameStore } from '../store/gameStore';
import { MessageCircle } from 'lucide-react';

function CharacterPanel() {
  const { characters, selectedCharacter, setSelectedCharacter } = useGameStore();

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">👥 角色列表</h2>

      {characters.length === 0 && (
        <div className="text-center text-gray-500 py-8">
          <p>当前幕没有可对话的角色</p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {characters.map((character) => (
          <div
            key={character.character_id}
            onClick={() => setSelectedCharacter(character)}
            className={`p-6 rounded-lg border-2 cursor-pointer transition-all ${
              selectedCharacter?.character_id === character.character_id
                ? 'border-blue-500 bg-blue-900/20'
                : 'border-gray-700 hover:border-gray-600'
            }`}
          >
            <div className="flex items-start justify-between mb-3">
              <div>
                <h3 className="text-xl font-bold mb-1">{character.name}</h3>
                <div className="text-sm text-gray-400">
                  {character.age}岁 · {character.occupation}
                </div>
              </div>
              <MessageCircle
                className={
                  selectedCharacter?.character_id === character.character_id
                    ? 'text-blue-500'
                    : 'text-gray-500'
                }
                size={24}
              />
            </div>

            <div className="text-sm text-gray-300 mb-3">
              <span className="text-gray-400">性格: </span>
              {character.personality}
            </div>

            {character.background && (
              <div className="text-sm text-gray-400 line-clamp-3">
                {character.background}
              </div>
            )}

            {selectedCharacter?.character_id === character.character_id && (
              <div className="mt-4 pt-4 border-t border-gray-700">
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    // 切换到聊天标签
                    document.querySelector('[data-tab="chat"]')?.click();
                  }}
                  className="w-full py-2 bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors"
                >
                  开始对话
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default CharacterPanel;
