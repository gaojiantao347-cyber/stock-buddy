import { create } from 'zustand'

interface WatchlistUIState {
  modalOpen: boolean
  open: () => void
  close: () => void
}

export const useWatchlistStore = create<WatchlistUIState>((set) => ({
  modalOpen: false,
  open: () => set({ modalOpen: true }),
  close: () => set({ modalOpen: false }),
}))
