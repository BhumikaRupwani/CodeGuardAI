import { loader } from '@monaco-editor/react'

import * as monaco from 'monaco-editor/editor/editor.api.js'

import 'monaco-editor/languages/definitions/python/register.js'
import 'monaco-editor/languages/definitions/javascript/register.js'
import 'monaco-editor/languages/features/typescript/register.js'

loader.config({ monaco })
