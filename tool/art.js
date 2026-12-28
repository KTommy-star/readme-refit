// Only fixed geometry and palette values enter the illustration. No fonts or external resources.
export const artNames = {
  book: '小狐狸与打开的书',
  orbit: '环绕星球运行的卫星',
  branch: '从主线汇合的代码分支',
}
export function makeArt(kind, dark) {
  const ink = dark ? '#F8EAD3' : '#17343C'
  const paper = dark ? '#163039' : '#FFF9EF'
  const orange = dark ? '#F5946C' : '#EE7951'
  const mint = dark ? '#63AC97' : '#8DBBA2'
  const gold = dark ? '#FAC778' : '#F4B34E'
  const quiet = dark ? '#93B6BB' : '#597679'
  const spark = (x, y, s, c) =>
    '<path transform="translate(' +
    x +
    ' ' +
    y +
    ') scale(' +
    s +
    ')" d="M0-20Q2-2 18 0Q2 3 0 20Q-3 3-18 0Q-3-3 0-20" fill="' +
    c +
    '" stroke="none"/>'
  const circle = (x, y, r, c) => '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c + '"/>'
  let art
  if (kind === 'book') {
    art =
      '<path fill="' +
      orange +
      '" d="M467 157 C392 164 365 117 382 44 Q398 60 424 64 C484 77 477 132 522 121 Z"/>' +
      '<path fill="' +
      paper +
      '" d="M383 45Q399 62 424 64L412 83L400 80L402 93L381 90Z"/>' +
      '<path fill="' +
      orange +
      '" d="M502 101 L505 16 Q512 6 546 46 Q580 33 616 46 Q646 7 653 16 L666 101 Q607 173 502 101Z"/>' +
      '<path fill="' +
      paper +
      '" d="M495 91Q523 65 559 93L583 111L609 92Q641 65 669 91Q649 135 581 141Q515 135 495 91Z"/>' +
      '<path d="M535 88q8-12 18 0m59 0q9-12 18 0M574 97h18l-9 9Z" fill="' +
      ink +
      '"/>' +
      '<path fill="' +
      mint +
      '" d="M452 123Q494 96 581 132Q643 96 709 123L704 190Q652 167 582 192Q504 167 453 190Z"/>' +
      '<path fill="' +
      paper +
      '" d="M470 109Q520 94 581 129Q648 94 691 109L689 173Q643 161 581 188Q517 161 473 173Z"/>' +
      '<path d="M580 130V187M491 129l57 10m-57 7l46 9m78-16l51-10m-43 26l42-9" stroke="' +
      quiet +
      '"/>' +
      '<path d="M636 107l17-3v45l-9-8-8 9Z" fill="' +
      orange +
      '"/>' +
      circle(498, 113, 12, orange) +
      circle(673, 113, 12, orange)
  } else if (kind === 'orbit') {
    art =
      '<ellipse cx="555" cy="102" rx="176" ry="46" transform="rotate(-17 555 102)" stroke="' +
      quiet +
      '" stroke-dasharray="7 12"/>' +
      circle(555, 102, 83, mint) +
      '<path d="M483 65Q535 121 626 61M477 135Q542 179 638 108" stroke="' +
      paper +
      '" stroke-width="14"/>' +
      '<path fill="' +
      orange +
      '" d="M478 100C381 152 410 169 513 143C694 98 728 35 631 61L626 49C778 12 710 115 519 161C358 200 380 138 479 85Z"/>' +
      circle(694, 37, 16, gold) +
      circle(430, 84, 9, orange)
  } else {
    art =
      '<path stroke="' +
      mint +
      '" stroke-width="13" d="M346 145H740M428 146C468 146 456 57 533 57H595C661 57 639 145 711 145"/>' +
      [370, 427, 555, 699, 750]
        .map((x, i) => circle(x, 145, 15, [paper, orange, gold, mint, paper][i]))
        .join('') +
      circle(529, 57, 20, orange) +
      circle(602, 57, 20, mint)
  }
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 210" width="1120" height="210" role="img">' +
    '<title>' +
    artNames[kind] +
    '</title><g stroke="' +
    ink +
    '" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="M40 128Q150 33 325 111M795 111Q900 30 1080 126" stroke="' +
    quiet +
    '" stroke-width="3" stroke-dasharray="3 13"/>' +
    spark(180, 84, 1.4, gold) +
    spark(245, 145, 0.9, mint) +
    spark(350, 34, 0.9, orange) +
    spark(801, 50, 1.3, mint) +
    spark(944, 122, 1.5, gold) +
    spark(1009, 68, 0.7, orange) +
    circle(114, 153, 8, orange) +
    circle(873, 132, 7, mint) +
    art +
    '</g></svg>'
  )
}
