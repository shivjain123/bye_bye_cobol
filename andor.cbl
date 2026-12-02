       IDENTIFICATION DIVISION.
       PROGRAM-ID. ANDORTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-ITEM     PIC X(16).
       01 WS-CODE     PIC X(05).
       01 WS-N        PIC 9(02).
       PROCEDURE DIVISION.
           MOVE 'BREAD AND BUTTER' TO WS-ITEM.
           IF WS-ITEM = 'BREAD AND BUTTER'
               DISPLAY 'ITEM MATCHES'
           END-IF.
           IF WS-ITEM = 'BREAD OR BUTTER'
               DISPLAY 'WRONG1'
           ELSE
               DISPLAY 'OR TEXT DIFFERS'
           END-IF.
           MOVE 'A=B' TO WS-CODE.
           IF WS-CODE = 'A=B'
               DISPLAY 'CODE A=B'
           END-IF.
           MOVE 'NO SPACES' TO WS-ITEM.
           IF WS-ITEM = 'NO SPACES'
               DISPLAY 'FIGURATIVE WORD IN TEXT'
           END-IF.
           MOVE 5 TO WS-N.
           IF WS-N > 1 AND WS-N < 9 OR WS-CODE = 'ZZ'
               DISPLAY 'REAL AND/OR WORK'
           END-IF.
           MOVE 'X (Y)' TO WS-ITEM.
           IF WS-ITEM = 'X (Y)'
               DISPLAY 'PARENS IN TEXT OK'
           END-IF.
           STOP RUN.