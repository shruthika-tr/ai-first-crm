import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { sendChatMessage } from '../../api/client'

const emptyForm = {
  hcp_name: null,
  interaction_date: null,
  meeting_type: null,
  products_discussed: null,
  sentiment: null,
  samples_requested: null,
  follow_up_required: null,
  summary: null,
  notes: null,
  interaction_id: null,
}

const initialState = {
  form: { ...emptyForm },
  interactionId: null,
  messages: [
    {
      id: 'welcome',
      role: 'assistant',
      content:
        'Welcome! Describe your HCP interaction in natural language and I will automatically fill the form on the left.\n\nTry: "I met Dr. Priya yesterday. She was interested in CardioPlus. She requested product samples. Meeting was positive."',
    },
  ],
  history: null,
  nextAction: null,
  professionalNotes: null,
  lastIntent: null,
  saved: false,
  loading: false,
  error: null,
}

export const submitChatMessage = createAsyncThunk(
  'hcpInteraction/submitChatMessage',
  async (message, { getState, rejectWithValue }) => {
    try {
      const { hcpInteraction } = getState()
      return await sendChatMessage({
        message,
        formState: hcpInteraction.form,
        interactionId: hcpInteraction.interactionId,
      })
    } catch (error) {
      const detail = error.response?.data?.detail
      return rejectWithValue(
        typeof detail === 'string' ? detail : 'Failed to reach the AI agent.',
      )
    }
  },
)

const hcpInteractionSlice = createSlice({
  name: 'hcpInteraction',
  initialState,
  reducers: {
    populateFormFromAI(state, action) {
      state.form = { ...state.form, ...action.payload }
    },
    resetSession(state) {
      state.form = { ...emptyForm }
      state.interactionId = null
      state.history = null
      state.nextAction = null
      state.professionalNotes = null
      state.lastIntent = null
      state.saved = false
      state.error = null
      state.loading = false
      state.messages = [
        {
          id: 'welcome-reset',
          role: 'assistant',
          content: 'Session reset. Describe a new HCP interaction whenever you are ready.',
        },
      ]
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitChatMessage.pending, (state, action) => {
        state.loading = true
        state.error = null
        state.messages.push({
          id: `user-${Date.now()}`,
          role: 'user',
          content: action.meta.arg,
        })
      })
      .addCase(submitChatMessage.fulfilled, (state, action) => {
        state.loading = false
        const payload = action.payload

        state.form = { ...state.form, ...payload.form }
        state.interactionId = payload.interaction_id || state.interactionId
        state.saved = payload.saved
        state.lastIntent = payload.intent
        state.history = payload.history ?? state.history
        state.nextAction = payload.next_action ?? state.nextAction
        state.professionalNotes = payload.professional_notes ?? state.professionalNotes

        state.messages.push({
          id: `assistant-${Date.now()}`,
          role: 'assistant',
          content: payload.message,
          meta: {
            intent: payload.intent,
            toolUsed: payload.tool_used,
            saved: payload.saved,
          },
        })
      })
      .addCase(submitChatMessage.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload
        state.messages.push({
          id: `error-${Date.now()}`,
          role: 'assistant',
          content: action.payload,
          meta: { isError: true },
        })
      })
  },
})

export const { populateFormFromAI, resetSession } = hcpInteractionSlice.actions
export default hcpInteractionSlice.reducer
