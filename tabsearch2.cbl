       IDENTIFICATION DIVISION.
       PROGRAM-ID. TABSEARCH2.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-T.
          05 WS-E PIC X OCCURS 3 TIMES.
       PROCEDURE DIVISION.
       MAIN-PARA.
           SEARCH WS-E
               AT END
                   DISPLAY 'DEAD AT END'
               WHEN WS-E(1) = 'X'
                   DISPLAY 'DEAD WHEN'
           END-SEARCH
           DISPLAY 'DONE'
           STOP RUN.
