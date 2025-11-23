import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const gameApi = {
  // 获取所有案件
  getCases: async () => {
    const response = await api.get('/cases');
    return response.data;
  },

  // 开始游戏
  startGame: async (playerName, caseId) => {
    const response = await api.post('/game/start', {
      player_name: playerName,
      case_id: caseId,
    });
    return response.data;
  },

  // 获取游戏进度
  getProgress: async (sessionId) => {
    const response = await api.get(`/game/${sessionId}/progress`);
    return response.data;
  },

  // 获取已发现的线索
  getClues: async (sessionId) => {
    const response = await api.get(`/game/${sessionId}/clues`);
    return response.data;
  },

  // 获取角色列表
  getCharacters: async (caseId, actNumber = null) => {
    const params = actNumber ? { act_number: actNumber } : {};
    const response = await api.get(`/characters/${caseId}`, { params });
    return response.data;
  },

  // 获取场景列表
  getScenes: async (caseId, actNumber = null) => {
    const params = actNumber ? { act_number: actNumber } : {};
    const response = await api.get(`/scenes/${caseId}`, { params });
    return response.data;
  },

  // 发送聊天消息
  sendMessage: async (sessionId, message, characterId = null, sceneId = null) => {
    const response = await api.post('/chat/message', {
      session_id: sessionId,
      message,
      character_id: characterId,
      scene_id: sceneId,
    });
    return response.data;
  },

  // 获取提示
  getHint: async (sessionId) => {
    const response = await api.get(`/chat/hint/${sessionId}`);
    return response.data;
  },
};

export default api;
