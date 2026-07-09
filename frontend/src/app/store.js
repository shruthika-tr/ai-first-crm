import { configureStore } from '@reduxjs/toolkit'
import hcpInteractionReducer from '../features/hcpInteraction/hcpInteractionSlice'

export const store = configureStore({
  reducer: {
    hcpInteraction: hcpInteractionReducer,
  },
})
