import { AnimatePresence, motion } from 'framer-motion'
import { ArrowUpDown, FileCheck2, Loader2, RotateCcw, Upload } from 'lucide-react'
import { useRef, useState } from 'react'
import ScoreBreakdownRow from '../components/ats/ScoreBreakdownRow'
import PageShell from '../components/layout/PageShell'
import { EASE_OUT_EXPO } from '../components/motion/easing'
import PillButton from '../components/ui/PillButton'
import TagPill from '../components/ui/TagPill'
import { RANK_CANDIDATES, RANK_ROLE_TITLE, RANK_SAMPLE_JD } from '../data/rankSamples'
import { rankResumes } from '../services/api'

export default function RankPage() {
  const fileInputRef = useRef(null)
  const [candidates, setCandidates] = useState(RANK_CANDIDATES)
  const [selectedFile, setSelectedFile] = useState(RANK_CANDIDATES[2].fileName)
  const [sortDir, setSortDir] = useState('desc')
  const [jobDescription, setJobDescription] = useState(RANK_SAMPLE_JD)
  const [uploadedFiles, setUploadedFiles] = useState([])
  const [isRanking, setIsRanking] = useState(false)
  const [mode, setMode] = useState('sample')
  const [showUploadPanel, setShowUploadPanel] = useState(false)

  const sortedCandidates = [...candidates].sort((a, b) =>
    sortDir === 'desc' ? b.score - a.score : a.score - b.score,
  )

  const selected =
    candidates.find((c) => c.fileName === selectedFile) ?? sortedCandidates[0] ?? null

  const handleBatchSubmit = async (e) => {
    e.preventDefault()
    if (uploadedFiles.length === 0) return
    setIsRanking(true)
    try {
      const res = await rankResumes({ files: uploadedFiles, jobDescription })
      setCandidates(res.candidates)
      setSelectedFile(res.candidates[0]?.fileName ?? '')
      setMode(res.mode || 'preview')
      setShowUploadPanel(false)
    } finally {
      setIsRanking(false)
    }
  }

  const handleResetSamples = () => {
    setCandidates(RANK_CANDIDATES)
    setSelectedFile(RANK_CANDIDATES[2].fileName)
    setUploadedFiles([])
    setJobDescription(RANK_SAMPLE_JD)
    setMode('sample')
  }

  return (
    <PageShell>
      {/* Header */}
      <section className="flex flex-col justify-between gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 sm:p-8 lg:flex-row lg:items-end">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <TagPill tone="brand">Batch screening</TagPill>
            <TagPill tone="neutral" mono>
              {candidates.length} resumes · {RANK_ROLE_TITLE}
            </TagPill>
          </div>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-0.025em] text-[var(--color-ink)] sm:text-4xl">
            Rank resumes against one role
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-[var(--color-text-secondary)]">
            Compare candidates side-by-side with required skill coverage, top gap, and layout issue
            counts. Select any row to inspect its 5-component score explanation.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {mode !== 'sample' && (
            <PillButton variant="secondary" size="sm" onClick={handleResetSamples}>
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Reset 8 samples</span>
            </PillButton>
          )}
          <PillButton
            variant="primary"
            size="sm"
            onClick={() => setShowUploadPanel((prev) => !prev)}
          >
            <Upload className="h-3.5 w-3.5" />
            <span>{showUploadPanel ? 'Close batch upload' : 'Upload resume batch'}</span>
          </PillButton>
        </div>
      </section>

      {/* Optional Batch Upload Drawer */}
      {showUploadPanel && (
        <form
          onSubmit={handleBatchSubmit}
          className="grid grid-cols-1 gap-5 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] lg:grid-cols-2"
        >
          <div>
            <h2 className="text-sm font-semibold text-[var(--color-ink)]">
              Select multiple PDF or DOCX resumes
            </h2>
            <p className="mt-1 text-xs text-[var(--color-text-secondary)]">
              Files are processed in memory and deleted after ranking.
            </p>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept=".pdf,.docx"
              className="hidden"
              onChange={(e) => setUploadedFiles(Array.from(e.target.files || []))}
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="mt-3 flex w-full cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-[var(--color-border)] bg-[var(--color-bg)] px-4 py-7 text-center hover:border-[var(--color-brand)]"
            >
              <Upload className="h-5 w-5 text-[var(--color-brand)]" />
              <span className="mt-2 text-xs font-semibold text-[var(--color-ink)]">
                {uploadedFiles.length > 0
                  ? `${uploadedFiles.length} resume file(s) selected`
                  : 'Click to select multiple resumes (PDF/DOCX)'}
              </span>
            </button>
          </div>

          <div className="flex flex-col gap-3">
            <label htmlFor="rank-jd" className="text-sm font-semibold text-[var(--color-ink)]">
              Shared job description
            </label>
            <textarea
              id="rank-jd"
              rows={4}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              className="w-full rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] p-3 text-xs leading-relaxed text-[var(--color-ink)] focus:border-[var(--color-brand)] focus:bg-white focus:outline-none"
            />
            <div className="flex justify-end">
              <PillButton
                type="submit"
                variant="primary"
                size="sm"
                disabled={uploadedFiles.length === 0 || isRanking}
              >
                {isRanking ? (
                  <>
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    <span>Ranking batch...</span>
                  </>
                ) : (
                  <span>Rank selected resumes</span>
                )}
              </PillButton>
            </div>
          </div>
        </form>
      )}

      {/* Main Ranking Table + Selected Row Explanation Panel */}
      <section className="grid grid-cols-1 items-start gap-6 xl:grid-cols-[1fr_360px]">
        <div className="overflow-hidden rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] shadow-[var(--shadow-card)]">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--color-border)] px-5 py-4">
            <div className="flex items-center gap-2">
              <FileCheck2 className="h-4 w-4 text-[var(--color-brand)]" />
              <h2 className="text-sm font-semibold text-[var(--color-ink)]">
                Candidate ranking table
              </h2>
            </div>
            <button
              type="button"
              onClick={() => setSortDir((d) => (d === 'desc' ? 'asc' : 'desc'))}
              className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-[var(--color-border)] bg-[var(--color-bg)] px-3 py-1 text-xs font-medium text-[var(--color-text-secondary)] hover:text-[var(--color-ink)]"
            >
              <ArrowUpDown className="h-3.5 w-3.5" />
              <span>Score: {sortDir === 'desc' ? 'High to low' : 'Low to high'}</span>
            </button>
          </div>
          <div className="border-b border-[var(--color-border)] bg-[var(--color-bg)] px-5 py-1.5 text-[11px] text-[var(--color-text-muted)] md:hidden">
            Swipe horizontally to view all columns · tap a row for details
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] border-collapse text-left">
              <thead>
                <tr className="border-b border-[var(--color-border)] bg-[var(--color-bg)] font-mono-num text-[11px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)]">
                  <th className="px-5 py-3">Rank</th>
                  <th className="px-4 py-3">File name</th>
                  <th className="px-4 py-3">Score</th>
                  <th className="px-4 py-3">Required skills</th>
                  <th className="px-4 py-3">Top gap</th>
                  <th className="px-5 py-3 text-right">Format issues</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--color-border)] text-sm">
                {sortedCandidates.map((row) => {
                  const isSelected = selected?.fileName === row.fileName
                  const scoreTone =
                    row.score >= 75
                      ? 'bg-[var(--color-success-soft)] text-[var(--color-success)] border-[#BBF7D0]'
                      : row.score >= 60
                        ? 'bg-[var(--color-brand-soft)] text-[var(--color-brand)] border-[#BFDBFE]'
                        : 'bg-[var(--color-penalty-soft)] text-[var(--color-penalty)] border-[#FECACA]'

                  return (
                    <tr
                      key={row.fileName}
                      onClick={() => setSelectedFile(row.fileName)}
                      className={`cursor-pointer transition-colors ${
                        isSelected
                          ? 'bg-[var(--color-brand-soft)]/70'
                          : 'hover:bg-[var(--color-bg)]'
                      }`}
                    >
                      <td className="font-mono-num px-5 py-3.5 font-bold text-[var(--color-ink)]">
                        #{row.rank}
                      </td>
                      <td className="px-4 py-3.5">
                        <div className="flex items-center gap-2">
                          <span
                            className={`h-2 w-2 rounded-full ${
                              isSelected ? 'bg-[var(--color-brand)]' : 'bg-transparent'
                            }`}
                          />
                          <span className="font-medium text-[var(--color-ink)]">
                            {row.fileName}
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3.5">
                        <span
                          className={`font-mono-num inline-flex rounded-full border px-2.5 py-0.5 text-xs font-bold ${scoreTone}`}
                        >
                          {row.score} / 100
                        </span>
                      </td>
                      <td className="font-mono-num px-4 py-3.5 text-xs font-medium text-[var(--color-ink)]">
                        {row.requiredMatched} of {row.requiredTotal}
                      </td>
                      <td className="px-4 py-3.5 text-xs text-[var(--color-text-secondary)]">
                        {row.topGap}
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <span
                          className={`font-mono-num inline-flex rounded-md px-2 py-0.5 text-xs font-semibold ${
                            row.formatIssues === 0
                              ? 'bg-[var(--color-success-soft)] text-[var(--color-success)]'
                              : 'bg-[var(--color-penalty-soft)] text-[var(--color-penalty)]'
                          }`}
                        >
                          {row.formatIssues} {row.formatIssues === 1 ? 'issue' : 'issues'}
                        </span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Selected candidate point-by-point panel */}
        <AnimatePresence mode="wait">
          {selected && (
            <motion.aside
              key={selected.fileName}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.22, ease: EASE_OUT_EXPO }}
              className="flex flex-col gap-5 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]"
            >
            <div className="flex items-start justify-between gap-3 border-b border-[var(--color-border)] pb-4">
              <div className="min-w-0">
                <span className="font-mono-num text-xs font-bold text-[var(--color-brand)]">
                  SELECTED · RANK #{selected.rank}
                </span>
                <h3 className="mt-1 truncate text-base font-semibold text-[var(--color-ink)]">
                  {selected.fileName}
                </h3>
                <p className="mt-0.5 text-xs text-[var(--color-text-secondary)]">
                  {selected.formatSummary}
                </p>
              </div>
              <div className="shrink-0 rounded-2xl bg-[var(--color-ink)] px-3 py-2 text-right text-white">
                <div className="font-mono-num text-lg leading-none font-bold">
                  {selected.score}
                </div>
                <div className="font-mono-num mt-0.5 text-[10px] text-white/75">/ 100</div>
              </div>
            </div>

            <div className="flex flex-col gap-3.5">
              <ScoreBreakdownRow label="Skills" score={selected.breakdown.skills} max={35} />
              <ScoreBreakdownRow
                label="Semantic relevance"
                score={selected.breakdown.semantic}
                max={25}
              />
              <ScoreBreakdownRow
                label="Experience & title"
                score={selected.breakdown.experience}
                max={15}
              />
              <ScoreBreakdownRow
                label="Education"
                score={selected.breakdown.education}
                max={5}
                tone={selected.breakdown.education === 5 ? 'success' : 'brand'}
              />
              <ScoreBreakdownRow
                label="ATS format"
                score={selected.breakdown.format}
                max={20}
                tone={selected.breakdown.format < 14 ? 'penalty' : 'brand'}
              />
            </div>

            <div className="rounded-xl border border-[#BBF7D0] bg-[var(--color-success-soft)] p-3.5">
              <div className="font-mono-num text-[11px] font-bold text-[var(--color-success)]">
                TOP RECOVERABLE FIX
              </div>
              <p className="mt-1 text-xs leading-relaxed text-[var(--color-ink)]">
                {selected.topFix}
              </p>
            </div>

            {selected.fileName === 'Amina_Tariq_Resume.pdf' && (
              <PillButton to="/results?sample=junior-ds" variant="primary" size="sm" className="w-full">
                Open full annotated report
              </PillButton>
            )}
            </motion.aside>
          )}
        </AnimatePresence>
      </section>
    </PageShell>
  )
}
