/**
 * All words of the pages that stand in for the wall when it cannot be shown: a missing page, an error, no connection.
 * Change them here and nowhere else. modules/offline builds the offline document from the same file.
 */
export const notFound = {
  code: '404',
  title: 'Page not found',
  line: 'This part of the wall was never built.',
  home: 'Return to the wall',
}

/** Every other error, whether the server or the browser has run into it. */
export const failure = {
  title: 'Something went wrong',
  line: 'The wall can’t be shown right now. Please try again in a moment.',
  retry: 'Try again',
  home: 'Return to the wall',
}

export const offline = {
  title: 'Connection interrupted',
  line: 'We couldn’t reach the wall. Check your connection and try again.',
  retry: 'Try again',
  /** Read out and shown below the link: after a try that has led back here, and when the browser reports a connection. */
  still: 'Still no answer from the wall.',
  back: 'A connection seems to be back.',
}
