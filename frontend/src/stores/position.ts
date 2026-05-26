import { create } from 'zustand'
import type { Position } from '../api/position'

interface PositionUIState {
  editing: Position | null
  modalOpen: boolean
  openCreate: () => void
  openEdit: (p: Position) => void
  close: () => void
}

export const usePositionStore = create<PositionUIState>((set) => ({
  editing: null,
  modalOpen: false,
  openCreate: () => set({ editing: null, modalOpen: true }),
  openEdit: (p) => set({ editing: p, modalOpen: true }),
  close: () => set({ editing: null, modalOpen: false }),
}))
