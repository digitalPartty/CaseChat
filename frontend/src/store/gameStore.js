import { create } from 'zustand';

export const useGameStore = create((set) => ({
  sessionId: null,
  caseId: null,
  currentAct: 1,
  clues: [],
  characters: [],
  scenes: [],
  chatHistory: [],
  selectedCharacter: null,
  selectedScene: null,

  setSessionId: (sessionId) => set({ sessionId }),
  setCaseId: (caseId) => set({ caseId }),
  setCurrentAct: (act) => set({ currentAct: act }),
  setClues: (clues) => set({ clues }),
  addClue: (clue) => set((state) => ({ clues: [...state.clues, clue] })),
  setCharacters: (characters) => set({ characters }),
  setScenes: (scenes) => set({ scenes }),
  
  addMessage: (message) => set((state) => ({
    chatHistory: [...state.chatHistory, message]
  })),
  
  setSelectedCharacter: (character) => set({ selectedCharacter: character }),
  setSelectedScene: (scene) => set({ selectedScene: scene }),
  
  reset: () => set({
    sessionId: null,
    caseId: null,
    currentAct: 1,
    clues: [],
    characters: [],
    scenes: [],
    chatHistory: [],
    selectedCharacter: null,
    selectedScene: null,
  }),
}));
