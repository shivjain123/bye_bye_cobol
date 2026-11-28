       IDENTIFICATION DIVISION.
       PROGRAM-ID. EVALTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-CODE      PIC X(01).
       01 WS-NUM       PIC 9(02).
       PROCEDURE DIVISION.
           MOVE 'B' TO WS-CODE.
           EVALUATE WS-CODE
               WHEN 'A'
                   DISPLAY 'IS A'
               WHEN 'B'
                   DISPLAY 'IS B'
               WHEN OTHER
                   DISPLAY 'IS OTHER'
           END-EVALUATE.
           MOVE 15 TO WS-NUM.
           EVALUATE TRUE
               WHEN WS-NUM < 10
                   DISPLAY 'SMALL'
               WHEN WS-NUM < 20
                   DISPLAY 'MEDIUM'
               WHEN OTHER
                   DISPLAY 'LARGE'
           END-EVALUATE.
           MOVE 3 TO WS-NUM.
           EVALUATE WS-NUM
               WHEN 1
                   DISPLAY 'ONE'
               WHEN 2
               WHEN 3
                   DISPLAY 'TWO OR THREE'
           END-EVALUATE.
           STOP RUN.