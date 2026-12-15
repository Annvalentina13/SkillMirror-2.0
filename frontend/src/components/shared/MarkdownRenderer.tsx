
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface MarkdownRendererProps {
  content: string;
}

export function MarkdownRenderer({
  content,
}: MarkdownRendererProps) {
  return (
    <div className="min-w-0 space-y-4 break-words text-sm leading-7 text-slate-300">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        skipHtml
        components={{
          h1: ({ children }) => (
            <h1 className="mb-4 mt-6 text-2xl font-bold text-slate-100">
              {children}
            </h1>
          ),

          h2: ({ children }) => (
            <h2 className="mb-3 mt-6 border-b border-slate-700 pb-2 text-xl font-semibold text-slate-100">
              {children}
            </h2>
          ),

          h3: ({ children }) => (
            <h3 className="mb-2 mt-5 text-lg font-semibold text-blue-300">
              {children}
            </h3>
          ),

          h4: ({ children }) => (
            <h4 className="mt-4 font-semibold text-slate-100">
              {children}
            </h4>
          ),

          p: ({ children }) => (
            <p className="my-3 leading-7">
              {children}
            </p>
          ),

          strong: ({ children }) => (
            <strong className="font-semibold text-slate-100">
              {children}
            </strong>
          ),

          em: ({ children }) => (
            <em className="italic text-slate-400">
              {children}
            </em>
          ),

          ul: ({ children }) => (
            <ul className="my-3 list-disc space-y-2 pl-6 marker:text-blue-400">
              {children}
            </ul>
          ),

          ol: ({ children }) => (
            <ol className="my-3 list-decimal space-y-2 pl-6 marker:text-blue-400">
              {children}
            </ol>
          ),

          li: ({ children }) => (
            <li className="pl-1">
              {children}
            </li>
          ),

          blockquote: ({ children }) => (
            <blockquote className="my-4 rounded-r-lg border-l-4 border-blue-500 bg-blue-500/5 px-4 py-2 text-slate-300">
              {children}
            </blockquote>
          ),

          a: ({ href, children }) => {
            if (!href || !/^https?:\/\//i.test(href)) {
              return <span>{children}</span>;
            }

            return (
              <a
                href={href}
                target="_blank"
                rel="noopener noreferrer"
                className="break-all text-blue-400 underline decoration-blue-400/40 underline-offset-4 hover:text-blue-300"
              >
                {children}
              </a>
            );
          },

          table: ({ children }) => (
            <div className="my-5 max-w-full overflow-x-auto rounded-xl border border-slate-700">
              <table className="w-full min-w-[500px] border-collapse text-left text-sm">
                {children}
              </table>
            </div>
          ),

          thead: ({ children }) => (
            <thead className="bg-slate-800 text-slate-100">
              {children}
            </thead>
          ),

          tbody: ({ children }) => (
            <tbody className="divide-y divide-slate-800">
              {children}
            </tbody>
          ),

          tr: ({ children }) => (
            <tr className="transition-colors hover:bg-slate-800/40">
              {children}
            </tr>
          ),

          th: ({ children }) => (
            <th className="border-b border-slate-700 px-4 py-3 align-top font-semibold">
              {children}
            </th>
          ),

          td: ({ children }) => (
            <td className="px-4 py-3 align-top text-slate-300">
              {children}
            </td>
          ),

          code: ({ children, className }) => (
            <code
              className={[
                "rounded bg-slate-800 px-1.5 py-0.5 font-mono text-xs text-blue-300",
                className,
              ]
                .filter(Boolean)
                .join(" ")}
            >
              {children}
            </code>
          ),

          pre: ({ children }) => (
            <pre className="my-4 overflow-x-auto rounded-xl border border-slate-700 bg-slate-950 p-4 font-mono text-sm [&_code]:bg-transparent [&_code]:p-0">
              {children}
            </pre>
          ),

          hr: () => (
            <hr className="my-6 border-slate-700" />
          ),

          img: () => null,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
